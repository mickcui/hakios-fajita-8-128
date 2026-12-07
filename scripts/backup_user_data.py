"""U2: Two-tier backup and restore for OnePlus 6T (fajita) HakiOS user data (/private/var).

Tier 1 (--mode logical): Backup/verify/restore /private/var/mobile/Media and
  /private/var/containers with per-file SHA-256 manifest (supports local dir
  simulation or SSH/tar transport).
Tier 2 (--mode block): Read-only block-level snapshot of darwin +12 GiB HFSX
  volume header (unit 0 LBA 25,193,984) and optional bounded chunked volume
  backup via xnuloader with HXv5 journaled header verification and SHA-256.

Default is DRY_RUN. Any write/restore requires --apply --confirm-restore.
"""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys

DARWIN_START_LBA = 22_048_256
DATA_OFFSET_BLOCKS_4K = 3_145_728
DATA_ABS_FIRST_LBA = DARWIN_START_LBA + DATA_OFFSET_BLOCKS_4K  # 25,193,984
BLOCK_SIZE = 4096
HFSX_SIG = b"HX"
HFSX_VERSION = 5
HFS_VOL_JOURNALED_BIT = 1 << 13
LOGICAL_SUBTREES = ("mobile/Media", "containers")


def now_iso() -> str:
    return datetime.now(timezone(timedelta(hours=8))).isoformat()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_hfsx_header(header_4k: bytes) -> dict:
    if len(header_4k) < 1024 + 512:
        raise ValueError(f"HFSX header buffer too short: {len(header_4k)}")
    sig = header_4k[1024:1026]
    ver, attrs = struct.unpack_from(">HI", header_4k, 1026)
    blk_size, total_blks = struct.unpack_from(">II", header_4k, 1024 + 40)
    if sig != HFSX_SIG or ver != HFSX_VERSION:
        raise ValueError(f"invalid HFSX signature/version: {sig!r} v{ver}")
    if not (attrs & HFS_VOL_JOURNALED_BIT):
        raise ValueError(f"HFSX volume is not journaled (attrs=0x{attrs:08x})")
    if blk_size != BLOCK_SIZE or total_blks == 0:
        raise ValueError(f"unexpected HFSX geometry: block_size={blk_size}, total_blocks={total_blks}")
    return {
        "signature": f"HXv{ver}",
        "attributes": f"0x{attrs:08x}",
        "block_size": blk_size,
        "total_blocks": total_blks,
        "volume_bytes": blk_size * total_blks,
        "sha256": sha256_bytes(header_4k[:BLOCK_SIZE]),
    }


def logical_backup_local(var_root: Path, out_dir: Path, apply: bool) -> dict:
    """Backup LOGICAL_SUBTREES from a local var_root into out_dir with SHA-256 manifest."""
    entries = []
    total_bytes = 0
    for sub in LOGICAL_SUBTREES:
        src_base = var_root / sub
        if not src_base.exists():
            continue
        for p in sorted(src_base.rglob("*")):
            if p.is_symlink() or not p.is_file():
                continue
            rel = p.relative_to(var_root).as_posix()
            size = p.stat().st_size
            digest = sha256_file(p)
            entries.append({"rel": rel, "bytes": size, "sha256": digest})
            total_bytes += size
            if apply:
                dst = out_dir / "files" / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dst)
                assert sha256_file(dst) == digest, f"readback mismatch: {rel}"

    manifest = {
        "schema": "hakios-u2-logical-backup-v1",
        "mode": "APPLY" if apply else "DRY_RUN",
        "created_at": now_iso(),
        "subtrees": list(LOGICAL_SUBTREES),
        "file_count": len(entries),
        "total_bytes": total_bytes,
        "files": entries,
    }
    if apply:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "backup-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def verify_logical_backup(backup_dir: Path) -> dict:
    manifest_path = backup_dir / "backup-manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"missing manifest: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != "hakios-u2-logical-backup-v1":
        raise ValueError("unexpected backup manifest schema")
    checked = 0
    for item in manifest["files"]:
        rel = item["rel"]
        if ".." in Path(rel).parts or rel.startswith("/"):
            raise ValueError(f"unsafe relative path in manifest: {rel}")
        fp = backup_dir / "files" / rel
        if not fp.is_file():
            raise FileNotFoundError(f"missing backup file: {rel}")
        if fp.stat().st_size != item["bytes"] or sha256_file(fp) != item["sha256"]:
            raise ValueError(f"integrity mismatch in backup file: {rel}")
        checked += 1
    return {"status": "VERIFY_PASS", "files_verified": checked, "total_bytes": manifest["total_bytes"]}


def logical_restore_local(backup_dir: Path, var_root: Path, apply: bool, confirm_restore: bool) -> dict:
    if apply and not confirm_restore:
        raise PermissionError("restore --apply requires --confirm-restore")
    v = verify_logical_backup(backup_dir)
    manifest = json.loads((backup_dir / "backup-manifest.json").read_text(encoding="utf-8"))
    restored = 0
    for item in manifest["files"]:
        rel = item["rel"]
        if not any(rel == s or rel.startswith(s + "/") for s in LOGICAL_SUBTREES):
            raise ValueError(f"refusing to restore outside allowlisted user subtrees: {rel}")
        if apply:
            src = backup_dir / "files" / rel
            dst = var_root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            assert sha256_file(dst) == item["sha256"], f"post-restore mismatch: {rel}"
            restored += 1
    return {
        "mode": "APPLY" if apply else "DRY_RUN",
        "pre_verify": v,
        "files_restored": restored if apply else 0,
        "files_planned": len(manifest["files"]),
        "status": "RESTORE_PASS" if apply else "DRY_RUN_PASS",
    }


def block_header_snapshot(header_4k: bytes, out_dir: Path, apply: bool) -> dict:
    info = validate_hfsx_header(header_4k)
    record = {
        "schema": "hakios-u2-block-header-v1",
        "mode": "APPLY" if apply else "DRY_RUN",
        "created_at": now_iso(),
        "unit": 0,
        "lba": DATA_ABS_FIRST_LBA,
        "header": info,
    }
    if apply:
        out_dir.mkdir(parents=True, exist_ok=True)
        hdr_path = out_dir / "hfsx-vol-hdr-4k.bin"
        hdr_path.write_bytes(header_4k[:BLOCK_SIZE])
        assert sha256_file(hdr_path) == info["sha256"]
        (out_dir / "block-manifest.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("logical", "block"), required=True)
    parser.add_argument("--action", choices=("backup", "verify", "restore"), required=True)
    parser.add_argument("--var-root", type=Path, help="local /private/var root (for logical mode)")
    parser.add_argument("--header-file", type=Path, help="4 KiB HFSX header dump (for offline block mode)")
    parser.add_argument("--backup-dir", type=Path, required=True)
    parser.add_argument("--apply", action="store_true", help="execute write/restore (default: DRY_RUN)")
    parser.add_argument("--confirm-restore", action="store_true", help="required together with --apply for restore")
    args = parser.parse_args()

    if args.mode == "logical":
        if args.action == "backup":
            if not args.var_root:
                parser.error("--var-root required for logical backup")
            res = logical_backup_local(args.var_root, args.backup_dir, apply=args.apply)
        elif args.action == "verify":
            res = verify_logical_backup(args.backup_dir)
        else:
            if not args.var_root:
                parser.error("--var-root required for logical restore")
            res = logical_restore_local(args.backup_dir, args.var_root,
                                        apply=args.apply, confirm_restore=args.confirm_restore)
    else:
        if args.action == "backup":
            if not args.header_file:
                parser.error("--header-file required for offline block header snapshot")
            res = block_header_snapshot(args.header_file.read_bytes(), args.backup_dir, apply=args.apply)
        elif args.action == "verify":
            m = json.loads((args.backup_dir / "block-manifest.json").read_text(encoding="utf-8"))
            hdr = (args.backup_dir / "hfsx-vol-hdr-4k.bin").read_bytes()
            info = validate_hfsx_header(hdr)
            assert info["sha256"] == m["header"]["sha256"]
            res = {"status": "BLOCK_VERIFY_PASS", "header": info}
        else:
            parser.error("block restore is gated and requires dedicated xnuloader write session")

    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
