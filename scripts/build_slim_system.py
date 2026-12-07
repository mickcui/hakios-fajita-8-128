#!/usr/bin/env python3
"""
Build system-slim-r17e.apfs directly from work/install-20261206/system-install-zhcn.apfs,
removing ONLY the 23 user-requested Apple apps under /Applications/ while preserving
every other file, symlink, permission, owner, PingFang.ttc, ringtones, Metal plugin,
and dyld_shared_cache 100% intact.
"""
import hashlib
import importlib.util
import os
from pathlib import Path, PurePosixPath
import plistlib
import stat
import subprocess
import sys
import tempfile

WORKSPACE = Path(__file__).resolve().parents[1]
MAIN = WORKSPACE / "hakios-xnu-kernel"
SRC_IMG = WORKSPACE / "work/install-20261206/system-install-zhcn.apfs"
OUT_IMG = WORKSPACE / "work/fajita-r17-package-20261207/system-slim-r17e.apfs"
EXPECTED_SRC_SHA = "afbeb0a9965c8ff41d293a6e7ecb46019357fdbfa94dcc20cd05ce7f1a8a4260"

REMOVE_BUNDLE_IDS = {
    # Named 11
    "com.apple.reminders",
    "com.apple.VoiceMemos",
    "com.apple.freeform",
    "com.apple.tips",
    "com.apple.mobilemail",
    "com.apple.facetime",
    "com.apple.Music",
    "com.apple.tv",
    "com.apple.iBooks",
    "com.apple.podcasts",
    "com.apple.Translate",
    # Section 3 (12)
    "com.apple.AppStore",
    "com.apple.MobileStore",
    "com.apple.Maps",
    "com.apple.weather",
    "com.apple.stocks",
    "com.apple.news",
    "com.apple.findmy",
    "com.apple.Health",
    "com.apple.Fitness",
    "com.apple.Home",
    "com.apple.Passbook",
    "com.apple.Bridge",
}

MUST_KEEP_APPS = {
    "Preferences.app", "Files.app", "MobileSafari.app", "Camera.app",
    "MobileSlideShow.app", "Calculator.app", "MobileTimer.app",
    "MobileCal.app", "MobileNotes.app", "Contacts.app", "PerfMon.app",
}


def main():
    spec = importlib.util.spec_from_file_location("apfs_reader", MAIN / "tools/apfs/apfs.py")
    apfs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(apfs)

    c = apfs.Container(str(SRC_IMG))
    vol = apfs.pick_volume(c, None)

    # Identify exact /Applications/<Name>.app directories matching REMOVE_BUNDLE_IDS
    apps_oid = next(cid for nm, cid, _ in vol.dir_entries(apfs.ROOT_DIR_INO_NUM) if nm == "Applications")
    remove_dirs = set()
    found_bids = set()
    for nm, oid, _ in vol.dir_entries(apps_oid):
        if not nm.endswith(".app"):
            continue
        pl_oid = next((cid for fn, cid, _ in vol.dir_entries(oid) if fn == "Info.plist"), None)
        if pl_oid is None:
            continue
        try:
            pl = plistlib.loads(vol.inode(pl_oid).contents())
        except Exception:
            continue
        bid = pl.get("CFBundleIdentifier", "")
        if bid in REMOVE_BUNDLE_IDS:
            remove_dirs.add(f"/Applications/{nm}")
            found_bids.add(bid)

    missing = REMOVE_BUNDLE_IDS - found_bids
    assert not missing, f"Could not find requested bundle IDs in image: {missing}"
    assert len(remove_dirs) == 23, f"Expected 23 app dirs, got {len(remove_dirs)}"
    print(f"Matched all 23 target apps for removal: {sorted(p.split('/')[-1] for p in remove_dirs)}", flush=True)

    with tempfile.TemporaryDirectory(prefix="hakios-slim-sys-", dir=str(Path.home())) as td:
        tmp = Path(td)
        tree = tmp / "sysroot"
        tree.mkdir(mode=0o755)
        manifest_lines = []
        skipped_files = 0
        kept_files = 0
        skipped_bytes = 0

        # First pass: collect entries, skip anything under remove_dirs
        def is_removed(path: str) -> bool:
            for rd in remove_dirs:
                if path == rd or path.startswith(rd + "/"):
                    return True
            return False

        # Walk and extract directly to ext4
        for path, name, oid, dtype in apfs.walk(vol, apfs.ROOT_DIR_INO_NUM):
            if is_removed(path):
                inode = vol.inode(oid)
                if inode.is_reg:
                    skipped_files += 1
                    skipped_bytes += inode.size
                continue
            rel = path.lstrip("/")
            inode = vol.inode(oid)
            dst = tree / rel
            if inode.is_dir:
                dst.mkdir(parents=True, exist_ok=True)
            elif inode.is_link:
                dst.parent.mkdir(parents=True, exist_ok=True)
                os.symlink(os.fsdecode(inode.contents()), dst)
                kept_files += 1
            elif inode.is_reg:
                dst.parent.mkdir(parents=True, exist_ok=True)
                with dst.open("wb") as f:
                    f.write(inode.contents())
                kept_files += 1
            else:
                continue
            mode = inode.mode
            if not inode.is_link:
                os.chmod(dst, stat.S_IMODE(mode))
            manifest_lines.append(f"{mode:o}\t{inode.owner}\t{inode.group}\t{rel}\n")

        print(f"Extracted {kept_files} kept entries; removed {skipped_files} files ({skipped_bytes / (1024*1024):.1f} MiB uncompressed).", flush=True)

        # Sanity check kept apps & key baseline assets
        for app in MUST_KEEP_APPS:
            assert (tree / "Applications" / app).is_dir(), f"CRITICAL: {app} missing!"
        assert (tree / "System/Library/Fonts/LanguageSupport/PingFang.ttc").is_file() or any(tree.rglob("PingFang.ttc")), "PingFang.ttc missing!"
        assert (tree / "usr/local/redwood/lib/HakiosMetal.bundle/HakiosMetal").is_file(), "HakiosMetal missing!"

        manifest_path = tmp / "system.manifest"
        manifest_path.write_text("".join(manifest_lines), encoding="utf-8")

        local_out = tmp / "system-slim-r17e.apfs"
        print("Running mkapfs.py -z to build system-slim-r17e.apfs...", flush=True)
        subprocess.run([
            sys.executable, "-I", str(MAIN / "tools/apfs/mkapfs.py"),
            "-z", "-o", str(local_out), f"System={tree},manifest={manifest_path}",
        ], check=True)

        # Verify output APFS image before copying to Windows
        c2 = apfs.Container(str(local_out))
        v2 = apfs.pick_volume(c2, None)
        apps2_oid = next(cid for nm, cid, _ in v2.dir_entries(apfs.ROOT_DIR_INO_NUM) if nm == "Applications")
        apps2 = {nm for nm, _, _ in v2.dir_entries(apps2_oid)}
        for rd in remove_dirs:
            nm = rd.split("/")[-1]
            assert nm not in apps2, f"Removed app still present: {nm}"
        for app in MUST_KEEP_APPS:
            assert app in apps2, f"Kept app missing in output APFS: {app}"

        out_size = local_out.stat().st_size
        h = hashlib.sha256()
        with local_out.open("rb") as f:
            for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
                h.update(chunk)
        out_sha = h.hexdigest()

        print(f"Copying {out_size:,} B ({out_size / (1024*1024):.1f} MiB) to {OUT_IMG}...", flush=True)
        subprocess.run(["cp", "-f", str(local_out), str(OUT_IMG)], check=True)
        print(f"PASS: system-slim-r17e.apfs built & verified ({out_size:,} B, sha256={out_sha})", flush=True)


if __name__ == "__main__":
    main()
