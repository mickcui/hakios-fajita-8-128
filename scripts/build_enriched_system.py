#!/usr/bin/env python3
"""
Build system-enriched-r17g.apfs from system-slim-r17e.apfs + selected high-value
modules extracted directly from the user's iOS 16.5 20F66 IPSW:
  1. System/Library/LinguisticData/ (Chinese zh/Chinese/Pinyin)
  2. System/Library/AccessibilityBundles/ (en + zh-Hans)
  3. System/Library/ScreenReader/ (en + zh-Hans)
  4. System/Library/Fonts/CoreAddition/AppleColorEmoji-160px.ttc (full untrimmed)
  5. System/Library/UserNotifications/ (en + zh-Hans)
  6. System/Library/PreinstalledAssetsV2/RequiredByOs/com_apple_MobileAsset_GameController_DB1/
  7. System/Library/PreinstalledAssetsV2/RequiredByOs/com_apple_MobileAsset_LanguageDetectorAssets/
  8. System/Library/Photos/ + System/Library/VideoProcessors/ (Photos basic edit & filters)
Preserves 100% of system-slim-r17e.apfs (23 removed apps stay removed, PingFang.ttc,
53 ringtones, UISounds, HakiosMetal, ADSP firmware, etc.).
"""
import hashlib
import importlib.util
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

WORKSPACE = Path(__file__).resolve().parents[1]
MAIN = WORKSPACE / "hakios-xnu-kernel"
SRC_IMG = WORKSPACE / "work/fajita-r17-package-20261207/system-slim-r17e.apfs"
OUT_IMG = WORKSPACE / "work/fajita-r17-package-20261207/system-enriched-r17g.apfs"
IPSW = Path(os.environ.get("HAKIOS_IPSW", "iPhone10,3,iPhone10,6_16.5_20F66_Restore.ipsw"))
ROOTFS_DMG_MEMBER = "096-04088-077.dmg"
SYSIMAGE = Path.home() / "hakios/sysimage"
SLT = SYSIMAGE / "rootfs.slt"
UNZBM = Path.home() / "hakios/xnu-deps/host/bin/unzbm"

KEEP_LANG = {"en", "Base", "English", "en_US", "en_GB", "zh_CN", "zh-Hans", "zh-Hans-CN"}

ENRICH_PREFIXES = (
    "System/Library/AccessibilityBundles/",
    "System/Library/ScreenReader/",
    "System/Library/UserNotifications/",
    "System/Library/PreinstalledAssetsV2/RequiredByOs/com_apple_MobileAsset_GameController_DB1/",
    "System/Library/PreinstalledAssetsV2/RequiredByOs/com_apple_MobileAsset_LanguageDetectorAssets/",
    "System/Library/Photos/",
    "System/Library/VideoProcessors/",
)
EMOJI_FONT = "System/Library/Fonts/CoreAddition/AppleColorEmoji-160px.ttc"

MUST_STAY_REMOVED = {
    "Reminders.app", "VoiceMemos.app", "Freeform.app", "Tips.app", "MobileMail.app",
    "FaceTime.app", "Music.app", "TV.app", "iBooks.app", "Podcasts.app", "Translate.app",
    "AppStore.app", "MobileStore.app", "Maps.app", "Weather.app", "Stocks.app",
    "News.app", "FindMy.app", "Health.app", "Fitness.app", "Home.app", "Passbook.app", "Bridge.app",
}
MUST_KEEP_APPS = {
    "Preferences.app", "Files.app", "MobileSafari.app", "Camera.app",
    "MobileSlideShow.app", "Calculator.app", "MobileTimer.app",
    "MobileCal.app", "MobileNotes.app", "Contacts.app", "PerfMon.app",
}


def want_enrich_path(path: str) -> bool:
    lproj = re.search(r"/([^/]+)\.lproj/", path)
    if lproj and lproj.group(1) not in KEEP_LANG:
        return False
    if path == EMOJI_FONT:
        return True
    if path.startswith("System/Library/LinguisticData/"):
        return any(k in path for k in ("zh", "Chinese", "Pinyin"))
    if path.startswith(ENRICH_PREFIXES):
        return True
    return False


def main():
    assert SRC_IMG.is_file(), f"Missing {SRC_IMG}"
    assert IPSW.is_file(), f"Missing {IPSW}"
    assert SLT.is_file(), f"Missing {SLT}"
    assert UNZBM.is_file(), f"Missing {UNZBM}"

    sel_spec = importlib.util.spec_from_file_location("sel", MAIN / "sysimage/select-system.py")
    sel = importlib.util.module_from_spec(sel_spec)
    sel_spec.loader.exec_module(sel)

    apfs_spec = importlib.util.spec_from_file_location("apfs", MAIN / "tools/apfs/apfs.py")
    apfs = importlib.util.module_from_spec(apfs_spec)
    apfs_spec.loader.exec_module(apfs)

    # 1. Scan rootfs.slt for all desired enrichment files, dirs, symlinks
    enrich_files = []
    enrich_meta = {}  # rel_path -> (mode, uid, gid, link_target_or_None)
    dir_meta = {}
    enrich_bytes = 0

    for e in sel.entries(str(SLT)):
        m = sel.mode_bits(e["Mode"])
        if m is None:
            continue
        p = e["Path"].lstrip("/")
        if not p:
            continue
        uid = int(e.get("User", "0") or 0) if str(e.get("User", "0")).isdigit() else 0
        gid = int(e.get("Group", "0") or 0) if str(e.get("Group", "0")).isdigit() else 0
        if stat.S_ISDIR(m):
            dir_meta[p] = (m, uid, gid)
            continue
        if not want_enrich_path(p):
            continue
        if stat.S_ISREG(m):
            enrich_files.append(p)
            enrich_meta[p] = (m, uid, gid, None)
            enrich_bytes += int(e.get("Size", "0") or 0)
        elif stat.S_ISLNK(m):
            target = e.get("Symbolic Link", "")
            enrich_meta[p] = (m, uid, gid, target)

    # Ensure all parent directories of enrich_meta are recorded
    needed_dirs = set()
    for p in enrich_meta:
        cur = Path(p).parent
        while str(cur) not in ("", "."):
            needed_dirs.add(cur.as_posix())
            cur = cur.parent

    print(f"Selected {len(enrich_files)} enrichment regular files ({enrich_bytes / (1024*1024):.1f} MiB uncompressed), "
          f"{len(enrich_meta) - len(enrich_files)} symlinks, {len(needed_dirs)} parent dirs.", flush=True)

    with tempfile.TemporaryDirectory(prefix="hakios-enrich-", dir=str(Path.home())) as td:
        tmp = Path(td)
        tree = tmp / "sysroot"
        tree.mkdir(mode=0o755)
        manifest = {}  # rel_path -> (mode, uid, gid)

        # 2. Extract base system-slim-r17e.apfs
        print("Extracting base system-slim-r17e.apfs...", flush=True)
        c = apfs.Container(str(SRC_IMG))
        vol = apfs.pick_volume(c, None)
        base_cnt = 0
        for path, name, oid, dtype in apfs.walk(vol, apfs.ROOT_DIR_INO_NUM):
            rel = path.lstrip("/")
            ino = vol.inode(oid)
            dst = tree / rel
            if ino.is_dir:
                dst.mkdir(parents=True, exist_ok=True)
            elif ino.is_link:
                dst.parent.mkdir(parents=True, exist_ok=True)
                if dst.exists() or dst.is_symlink():
                    dst.unlink()
                os.symlink(os.fsdecode(ino.contents()), dst)
                base_cnt += 1
            elif ino.is_reg:
                dst.parent.mkdir(parents=True, exist_ok=True)
                with dst.open("wb") as f:
                    f.write(ino.contents())
                base_cnt += 1
            else:
                continue
            if not ino.is_link:
                os.chmod(dst, stat.S_IMODE(ino.mode))
            manifest[rel] = (ino.mode, ino.owner, ino.group)
        print(f"Base extracted: {base_cnt} files/links.", flush=True)

        # 3. Copy rootfs.dmg out of IPSW and extract ONLY enrich_files via 7z
        dmg = tmp / "rootfs.dmg"
        print(f"Copying {ROOTFS_DMG_MEMBER} out of IPSW...", flush=True)
        subprocess.run([sys.executable, str(SYSIMAGE / "ipsw-member.py"), str(IPSW), ROOTFS_DMG_MEMBER, str(dmg)], check=True)

        flist = tmp / "enrich.files"
        flist.write_text("\n".join(enrich_files) + "\n", encoding="utf-8")
        ext_dir = tmp / "extracted"
        ext_dir.mkdir()
        print(f"Running 7z x for {len(enrich_files)} files...", flush=True)
        subprocess.run(["7z", "x", "-y", f"-o{ext_dir}", str(dmg), f"@{flist}"],
                       stdout=subprocess.DEVNULL, check=True)
        dmg.unlink()  # free 4.7 GB immediately

        # 4. Decompress any LZBITMAP (:com.apple.decmpfs) files via unzbm
        decmp_files = [str(p)[:-len(":com.apple.decmpfs")] for p in ext_dir.rglob("*:com.apple.decmpfs")]
        if decmp_files:
            print(f"Running unzbm on {len(decmp_files)} LZBITMAP files...", flush=True)
            for i in range(0, len(decmp_files), 200):
                subprocess.run([str(UNZBM)] + decmp_files[i:i+200], check=True)
        leftovers = list(ext_dir.rglob("*:com.apple.*"))
        assert not leftovers, f"{len(leftovers)} compressed attribute files left over!"

        # 5. Merge extracted files, dirs, symlinks into tree + manifest
        for d in sorted(needed_dirs):
            dst = tree / d
            dst.mkdir(parents=True, exist_ok=True)
            if d not in manifest:
                m, u, g = dir_meta.get(d, (stat.S_IFDIR | 0o755, 0, 0))
                os.chmod(dst, stat.S_IMODE(m))
                manifest[d] = (m, u, g)

        added = 0
        replaced = 0
        for p, (m, u, g, target) in sorted(enrich_meta.items()):
            dst = tree / p
            dst.parent.mkdir(parents=True, exist_ok=True)
            existed = p in manifest
            if stat.S_ISLNK(m):
                if dst.exists() or dst.is_symlink():
                    dst.unlink()
                os.symlink(target, dst)
            else:
                src = ext_dir / p
                assert src.is_file(), f"7z did not extract {p}"
                if dst.exists() or dst.is_symlink():
                    dst.unlink()
                os.replace(src, dst)
                os.chmod(dst, stat.S_IMODE(m))
            manifest[p] = (m, u, g)
            if existed:
                replaced += 1
            else:
                added += 1
        print(f"Merged enrichment: {added} added, {replaced} replaced (e.g. full AppleColorEmoji).", flush=True)

        # Sanity checks before packing
        emoji_sz = (tree / EMOJI_FONT).stat().st_size
        assert emoji_sz > 100 * 1024 * 1024, f"Expected full >100 MiB emoji font, got {emoji_sz}"
        for app in MUST_KEEP_APPS:
            assert (tree / "Applications" / app).is_dir(), f"Missing kept app {app}"
        for app in MUST_STAY_REMOVED:
            assert not (tree / "Applications" / app).exists(), f"Removed app reappeared: {app}"

        manifest_path = tmp / "system.manifest"
        with manifest_path.open("w", encoding="utf-8") as mf:
            for rel, (m, u, g) in sorted(manifest.items()):
                mf.write(f"{m:o}\t{u}\t{g}\t{rel}\n")

        local_out = tmp / "system-enriched-r17g.apfs"
        print("Running mkapfs.py -z to build system-enriched-r17g.apfs...", flush=True)
        subprocess.run([
            sys.executable, "-I", str(MAIN / "tools/apfs/mkapfs.py"),
            "-z", "-o", str(local_out), f"System={tree},manifest={manifest_path}",
        ], check=True)

        # Verify output APFS
        c2 = apfs.Container(str(local_out))
        v2 = apfs.pick_volume(c2, None)
        apps2_oid = next(cid for nm, cid, _ in v2.dir_entries(apfs.ROOT_DIR_INO_NUM) if nm == "Applications")
        apps2 = {nm for nm, _, _ in v2.dir_entries(apps2_oid)}
        for app in MUST_STAY_REMOVED:
            assert app not in apps2, f"Removed app present in output: {app}"
        for app in MUST_KEEP_APPS:
            assert app in apps2, f"Kept app missing in output: {app}"

        out_size = local_out.stat().st_size
        h = hashlib.sha256()
        with local_out.open("rb") as f:
            for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
                h.update(chunk)
        out_sha = h.hexdigest()

        print(f"Copying {out_size:,} B ({out_size / (1024*1024):.1f} MiB) to {OUT_IMG}...", flush=True)
        subprocess.run(["cp", "-f", str(local_out), str(OUT_IMG)], check=True)
        print(f"PASS: system-enriched-r17g.apfs built & verified ({out_size:,} B / {out_size/(1024*1024):.1f} MiB, sha256={out_sha})", flush=True)


if __name__ == "__main__":
    main()
