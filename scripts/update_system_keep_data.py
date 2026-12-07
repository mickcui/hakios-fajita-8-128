#!/usr/bin/env python3
"""U1 / N7 Lossless System & Boot-Only Updater for OnePlus 6T (fajita).

Default mode is DRY-RUN (zero device writes).
Never formats or flashes `darwin` data volume, never writes GPT, and never touches `boot_b`.

Three mandatory safety fences for `--system`:
  Fence 1: Verify new system.apfs has APFS NXSB magic and fits strictly below +12 GiB
           (default safety cap 10 GiB; hard cap 12 GiB - 1 MiB to account for KHSYSIMG 1 MiB offset).
  Fence 2: Before any write, read back darwin +12 GiB (LBA 25,193,984) 4 KiB HFSX volume header,
           verify HX v5 + journaled bit + 4 KiB block size, and record its SHA-256.
  Fence 3: After `oem darwinfinish`, read back darwin +12 GiB 4 KiB HFSX header again and assert
           byte-for-byte identity with Fence 2.
"""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time

DEFAULT_FASTBOOT = Path(r"C:\adb\fastboot.exe")
DARWIN_FIRST_LBA = 22048256
UFS_DATA_FIRST_4K = 3145728  # 12 GiB in 4 KiB blocks
HFSX_ABS_LBA = DARWIN_FIRST_LBA + UFS_DATA_FIRST_4K  # 25,193,984
SYSIMG_OFFSET_BYTES = 1 * 1024 * 1024  # 1 MiB
DATA_OFFSET_BYTES = UFS_DATA_FIRST_4K * 4096  # 12 GiB
DEFAULT_SYS_CAP_BYTES = 10 * 1024 * 1024 * 1024  # 10 GiB recommended safety cap
HARD_SYS_CAP_BYTES = DATA_OFFSET_BYTES - SYSIMG_OFFSET_BYTES  # 12 GiB - 1 MiB absolute ceiling
BOOT_A_MAX_BYTES = 64 * 1024 * 1024  # 64 MiB boot_a partition size
PIECE_BYTES = 512 * 1024 * 1024  # 512 MiB Stage 3 piece size


def sha256_file(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_system_apfs(path: Path, allow_up_to_12g: bool = False) -> dict:
    """Fence 1: verify system.apfs exists, has APFS NXSB magic, and fits below +12 GiB."""
    if not path.is_file():
        raise ValueError(f"system APFS not found: {path}")
    size = path.stat().st_size
    if size <= 4096 or size % 4096 != 0:
        raise ValueError(f"system APFS size {size} must be > 4096 and 4 KiB aligned")
    cap = HARD_SYS_CAP_BYTES if allow_up_to_12g else DEFAULT_SYS_CAP_BYTES
    if size > cap:
        raise ValueError(
            f"system APFS size {size} exceeds {'hard 12 GiB - 1 MiB' if allow_up_to_12g else 'default 10 GiB'} cap ({cap})"
        )
    if SYSIMG_OFFSET_BYTES + size > DATA_OFFSET_BYTES:
        raise ValueError("system APFS would intrude into +12 GiB HFSX data volume")
    with path.open("rb") as f:
        head = f.read(4096)
    if head[32:36] != b"NXSB":
        raise ValueError(f"system APFS missing NXSB magic at offset 32 (got {head[32:36]!r})")
    return {
        "file": str(path),
        "bytes": size,
        "sha256": sha256_file(path),
        "end_offset_in_darwin": SYSIMG_OFFSET_BYTES + size,
        "headroom_before_hfsx_bytes": DATA_OFFSET_BYTES - (SYSIMG_OFFSET_BYTES + size),
    }


def validate_boot_image(path: Path) -> dict:
    """Fence 1b: verify Android v1 boot_a image fits within 64 MiB."""
    if not path.is_file():
        raise ValueError(f"boot image not found: {path}")
    size = path.stat().st_size
    if size < 4096 or size > BOOT_A_MAX_BYTES:
        raise ValueError(f"boot image size {size} out of bounds (4096..{BOOT_A_MAX_BYTES})")
    with path.open("rb") as f:
        hdr = f.read(4096)
    if hdr[:8] != b"ANDROID!":
        raise ValueError("boot image missing ANDROID! magic")
    header_version = struct.unpack_from("<I", hdr, 40)[0]
    if header_version != 1:
        raise ValueError(f"expected Android boot header v1, got v{header_version}")
    return {"file": str(path), "bytes": size, "sha256": sha256_file(path), "target_slot": "boot_a"}


def validate_hfsx_header(block_4k: bytes) -> dict:
    """Fence 2: verify 4 KiB block read from darwin +12 GiB is a valid journaled HFSX v5 header."""
    if len(block_4k) < 4096:
        raise ValueError(f"HFSX header readback too short: {len(block_4k)} bytes")
    hdr = block_4k[1024:1536]
    if hdr[:4] != b"HX\0\5":
        raise ValueError(f"invalid HFSX v5 signature at +12 GiB: {hdr[:4]!r}")
    attrs = struct.unpack_from(">I", hdr, 4)[0]
    if (attrs & 0x2000) == 0:
        raise ValueError(f"HFSX volume at +12 GiB is not journaled (attrs=0x{attrs:x})")
    blk_sz = struct.unpack_from(">I", hdr, 40)[0]
    total_blks = struct.unpack_from(">I", hdr, 44)[0]
    if blk_sz != 4096 or total_blks == 0:
        raise ValueError(f"unexpected HFSX geometry: blockSize={blk_sz} totalBlocks={total_blks}")
    return {
        "signature": "HXv5",
        "attributes": f"0x{attrs:08x}",
        "block_size": blk_sz,
        "total_blocks": total_blks,
        "volume_bytes": blk_sz * total_blks,
        "sha256": sha256_bytes(block_4k[:4096]),
    }


def verify_hfsx_unchanged(before: bytes, after: bytes) -> dict:
    """Fence 3: assert +12 GiB HFSX header is byte-for-byte identical after Stage 3 write."""
    if before[:4096] != after[:4096]:
        raise RuntimeError(
            f"CRITICAL: +12 GiB HFSX header changed! before={sha256_bytes(before[:4096])} after={sha256_bytes(after[:4096])}"
        )
    return {"unchanged": True, "sha256": sha256_bytes(after[:4096])}


class FastbootClient:
    def __init__(self, exe: Path = DEFAULT_FASTBOOT):
        self.exe = exe

    def run(self, *args, serial: str | None = None, timeout: int = 120) -> str:
        cmd = [str(self.exe), *(["-s", serial] if serial else []), *map(str, args)]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        out = (p.stdout + "\n" + p.stderr).strip()
        if p.returncode != 0:
            raise RuntimeError(f"fastboot {' '.join(map(str, args))} failed (rc={p.returncode}): {out}")
        return out


def execute_update(
    *,
    system_apfs: Path | None,
    boot_img: Path | None,
    loader_img: Path | None,
    evidence_dir: Path,
    apply: bool,
    allow_up_to_12g: bool,
    fb: FastbootClient,
    unit: int = 0,
    piece_bytes: int = PIECE_BYTES,
    hfsx_abs_lba: int = HFSX_ABS_LBA,
) -> dict:
    if system_apfs is None and boot_img is None:
        raise ValueError("must specify at least --system or --boot-only")
    evidence_dir.mkdir(parents=True, exist_ok=True)
    report: dict = {
        "mode": "APPLY" if apply else "DRY_RUN",
        "preserved_partitions": ["boot_b", "darwin:+12GiB HFSX", "userdata", "GPT"],
        "fences": {},
    }

    if system_apfs is not None:
        report["fences"]["fence1_system_apfs"] = validate_system_apfs(system_apfs, allow_up_to_12g=allow_up_to_12g)
    if boot_img is not None:
        report["fences"]["fence1b_boot_a"] = validate_boot_image(boot_img)

    if not apply:
        report["plan"] = []
        if system_apfs is not None:
            size = report["fences"]["fence1_system_apfs"]["bytes"]
            n_pieces = (size + piece_bytes - 1) // piece_bytes
            report["plan"].append(
                f"Stage 3 only: readback HFSX header at unit {unit} LBA {hfsx_abs_lba} (Fence 2) -> "
                f"darwinstart + {n_pieces} x darwinpiece + darwinfinish -> readback HFSX header (Fence 3)"
            )
        if boot_img is not None:
            report["plan"].append(
                f"Boot-only: flash boot_a ({boot_img.name}) -> readpart boot_a byte-for-byte check -> set_active a (boot_b untouched)"
            )
        report["status"] = "DRY_RUN_PASS"
        (evidence_dir / "update-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return report

    # Live APPLY path (only entered with explicit --apply --i-confirm-data-preservation)
    if system_apfs is not None:
        if loader_img is not None:
            fb.run("boot", loader_img, timeout=30)
            time.sleep(6)
        pre_hdr = evidence_dir / "hfsx-hdr-before.bin"
        fb.run("oem", "darwininfo", serial="xnuloader", timeout=20)
        fb.run("oem", "readunit", str(unit), str(hfsx_abs_lba), "1", serial="xnuloader", timeout=30)
        fb.run("get_staged", pre_hdr, serial="xnuloader", timeout=30)
        pre_bytes = pre_hdr.read_bytes()
        report["fences"]["fence2_hfsx_before"] = validate_hfsx_header(pre_bytes)

        size = system_apfs.stat().st_size
        n_pieces = (size + piece_bytes - 1) // piece_bytes
        fb.run("oem", "darwinstart", serial="xnuloader", timeout=30)
        with tempfile.TemporaryDirectory(prefix="u1-piece-") as tmpd:
            piece_path = Path(tmpd) / "piece.bin"
            with system_apfs.open("rb") as sf:
                for _ in range(n_pieces):
                    chunk = sf.read(piece_bytes)
                    piece_path.write_bytes(chunk)
                    fb.run("oem", "ramdisk", serial="xnuloader", timeout=20)
                    fb.run("stage", piece_path, serial="xnuloader", timeout=180)
                    fb.run("oem", "darwinpiece", serial="xnuloader", timeout=180)
        fb.run("oem", "darwinfinish", str(int(time.time())), serial="xnuloader", timeout=120)

        post_hdr = evidence_dir / "hfsx-hdr-after.bin"
        fb.run("oem", "readunit", str(unit), str(hfsx_abs_lba), "1", serial="xnuloader", timeout=30)
        fb.run("get_staged", post_hdr, serial="xnuloader", timeout=30)
        post_bytes = post_hdr.read_bytes()
        report["fences"]["fence3_hfsx_after"] = verify_hfsx_unchanged(pre_bytes, post_bytes)
        if boot_img is None:
            fb.run("reboot", serial="xnuloader", timeout=20)

    if boot_img is not None:
        want = boot_img.read_bytes()
        fb.run("flash", "boot_a", boot_img, timeout=60)
        if loader_img is not None:
            fb.run("boot", loader_img, timeout=30)
        rb_boot = evidence_dir / "boot_a-readback.img"
        fb.run("oem", "readpart", "boot_a", serial="xnuloader", timeout=60)
        fb.run("get_staged", rb_boot, serial="xnuloader", timeout=60)
        got = rb_boot.read_bytes()
        if len(got) < len(want) or got[:len(want)] != want:
            raise RuntimeError("boot_a readback mismatch; aborting before set_active a")
        report["fences"]["boot_a_readback"] = {"matched_bytes": len(want), "sha256": sha256_bytes(want)}
        fb.run("set_active", "a", timeout=20)

    report["status"] = "APPLY_PASS"
    (evidence_dir / "update-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--system", type=Path, default=None, help="New system.apfs to write via Stage 3 only")
    parser.add_argument("--boot-only", type=Path, default=None, help="New boot_a Android v1 image (boot_b untouched)")
    parser.add_argument("--loader", type=Path, default=None, help="USB loader image for xnuloader boot/readback")
    parser.add_argument("--hfsx-lba", type=int, default=HFSX_ABS_LBA, help="Absolute LBA of darwin +12 GiB HFSX header")
    parser.add_argument("--evidence-dir", type=Path, required=True, help="Directory to store readbacks and report")
    parser.add_argument("--allow-up-to-12g", action="store_true", help="Raise system cap from 10 GiB to 12 GiB - 1 MiB")
    parser.add_argument("--apply", action="store_true", help="Execute live device writes (default is dry-run)")
    parser.add_argument("--i-confirm-data-preservation", action="store_true", help="Required together with --apply")
    args = parser.parse_args()

    if args.apply and not args.i_confirm_data_preservation:
        raise SystemExit("Refusing --apply without --i-confirm-data-preservation")

    report = execute_update(
        system_apfs=args.system,
        boot_img=args.boot_only,
        loader_img=args.loader,
        evidence_dir=args.evidence_dir,
        apply=args.apply,
        allow_up_to_12g=args.allow_up_to_12g,
        fb=FastbootClient(),
        hfsx_abs_lba=args.hfsx_lba,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
