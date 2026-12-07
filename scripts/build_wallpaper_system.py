#!/usr/bin/env python3
"""Add a fajita wallpaper variant to a verified local APFS system image (Linux/WSL)."""

import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile


KERNEL = Path(__file__).resolve().parents[1] / "hakios-xnu-kernel"
APFS_TOOLS = KERNEL / "tools/apfs"
sys.path.insert(0, str(APFS_TOOLS))
import apfs


WALLPAPER = Path("Library/Wallpaper")
COLLECTION = WALLPAPER / "Collections/iOS_16~iphone.wallpaperCollection/Wallpapers"
GENERATOR = KERNEL / "sysimage/wallpaper-variant.py"
UF_COMPRESSED = 0x20


def image_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(image, extract_to=None):
    """Census visible file contents and metadata supported by the project APFS writer."""
    entries = {}
    with closing(apfs.Container(str(image))) as container:
        volumes = container.volumes()
        if len(volumes) != 1 or volumes[0].volname != "System":
            raise ValueError("expected a project-built image with one System volume")
        volume = volumes[0]
        if volume.sealed or volume.case_insensitive or volume.num_snapshots or volume.num_other:
            raise ValueError("System has metadata unsupported by the project APFS writer")
        root = volume.inode(apfs.ROOT_DIR_INO_NUM)
        mtime = root.mod_time // 10**9
        entries["."] = (root.mode, root.owner, root.group, root.mod_time, None)
        kinds = {stat.S_IFDIR: 4, stat.S_IFREG: 8, stat.S_IFLNK: 10}
        for path, name, oid, dtype in apfs.walk(volume, apfs.ROOT_DIR_INO_NUM):
            if not name or name in (".", "..") or any(char in name for char in "/\t\n\r\0"):
                raise ValueError(f"invalid path in System: {path!r}")
            relative = path[1:]
            inode = volume.inode(oid)
            if kinds.get(inode.ifmt) != dtype or (not inode.is_dir and inode.nlink != 1):
                raise ValueError(f"unsupported inode type or hard link: {path}")
            if inode.bsd_flags & ~UF_COMPRESSED:
                raise ValueError(f"unsupported BSD flags on {path}")
            allowed = set()
            if inode.is_link:
                allowed.add(apfs.SYMLINK_EA_NAME)
            if inode.is_reg and inode.decmpfs is not None:
                allowed.add(apfs.DECMPFS_XATTR_NAME)
                allowed.add(apfs.RSRC_FORK_XATTR_NAME)
            if set(inode.xattrs) - allowed:
                raise ValueError(f"unsupported extended attributes on {path}")
            data = None if inode.is_dir else inode.contents()
            if data is not None and len(data) != inode.size:
                raise ValueError(f"incomplete read of {path}")
            digest = None if data is None else hashlib.sha256(data).hexdigest()
            if relative in entries:
                raise ValueError(f"duplicate path in System: {path}")
            entries[relative] = (inode.mode, inode.owner, inode.group, inode.mod_time, digest)
            if extract_to is None:
                continue
            destination = extract_to / relative
            if inode.is_dir:
                destination.mkdir()
            elif inode.is_link:
                destination.symlink_to(os.fsdecode(data))
            else:
                with destination.open("xb") as stream:
                    stream.write(data)
    return entries, mtime


def build(baseline, expected_sha, output):
    if output.exists() or output.is_symlink():
        raise ValueError(f"refusing to replace {output}")
    if image_digest(baseline) != expected_sha:
        raise ValueError("baseline SHA-256 mismatch")
    with tempfile.TemporaryDirectory(prefix="hakios-wallpaper-") as temp:
        work = Path(temp)
        tree = work / "base"
        tree.mkdir()
        print("Reading the baseline System volume", flush=True)
        original, mtime = inventory(baseline, tree)

        staged = work / "variant"
        cmd = [sys.executable, "-I", str(GENERATOR), str(tree / WALLPAPER), str(staged),
               "--width", "360", "--height", "780", "--scale", "3"]
        variant = json.loads(subprocess.check_output(cmd))
        if variant["selection"] == "exact":
            raise ValueError("the baseline already contains the target variant")
        source = staged / variant["variant"]
        target = COLLECTION / source.name
        source.rename(tree / target)
        expected = dict(original)
        new_paths = sorted([target, *(p.relative_to(tree) for p in (tree / target).rglob("*"))])
        for relative in new_paths:
            item = tree / relative
            mode = (stat.S_IFDIR | 0o755) if item.is_dir() else (stat.S_IFREG | 0o644)
            name = relative.as_posix()
            if name in expected:
                raise ValueError(f"variant would overwrite {name}")
            digest = None if item.is_dir() else variant["files"][relative.relative_to(target).as_posix()]
            expected[name] = (mode, 0, 0, mtime * 10**9, digest)

        manifest = work / "system.manifest"
        with manifest.open("w", encoding="utf-8", errors="surrogateescape") as stream:
            for name, (mode, uid, gid, _, _) in sorted(expected.items()):
                if name != ".":
                    stream.write(f"{mode:o}\t{uid}\t{gid}\t{name}\n")
        candidate = work / "system.apfs"
        subprocess.run([sys.executable, "-I", str(APFS_TOOLS / "mkapfs.py"), "-z", "--time", str(mtime),
                        "-o", str(candidate), f"System={tree},manifest={manifest}"], check=True)
        print("Comparing the candidate with the full baseline census", flush=True)
        actual, _ = inventory(candidate)
        if actual != expected:
            different = [n for n in sorted(actual.keys() | expected.keys()) if actual.get(n) != expected.get(n)]
            raise ValueError(f"unexpected differences in {len(different)} candidate entries: {different[:5]}")
        if image_digest(baseline) != expected_sha:
            raise ValueError("the baseline changed during the build")
        report = {
            "baseline_sha256": expected_sha,
            "unchanged_entries": len(original),
            "added_entries": len(new_paths),
            "added_path": target.as_posix(),
            "candidate": {"file": candidate.name, "bytes": candidate.stat().st_size, "sha256": image_digest(candidate)},
            "variant": variant,
        }
        # Publish both files together, within the output filesystem.
        with tempfile.TemporaryDirectory(prefix=".wallpaper-system-", dir=output.parent) as temp_output:
            finished = Path(temp_output) / "ready"
            finished.mkdir()
            shutil.copyfile(candidate, finished / candidate.name)
            if image_digest(finished / candidate.name) != report["candidate"]["sha256"]:
                raise ValueError("candidate copy differs from the verified image")
            (finished / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            output.mkdir()
            try:
                finished.rename(output)
            except OSError:
                output.rmdir()
                raise
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path, help="new directory for system.apfs and verification.json")
    parser.add_argument("--baseline-sha256", required=True)
    args = parser.parse_args()
    build(args.baseline, args.baseline_sha256.lower(), args.output)


if __name__ == "__main__":
    main()
