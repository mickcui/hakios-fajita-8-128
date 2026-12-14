#!/usr/bin/env python3
"""Replay a pinned iOS 26 reference on Linux from two local Git repositories."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile


LOCK = json.loads(Path(__file__).with_name("inputs.json").read_text(encoding="utf-8"))


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()


def check(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected}, got {actual}")


def unpack(repo, commit, target, paths):
    # Read committed blobs only. Do not copy an existing checkout's output or scripts.
    with tempfile.TemporaryFile() as stream:
        subprocess.run(["git", "-C", repo, "archive", commit, *paths], stdout=stream, check=True)
        stream.seek(0)
        with tarfile.open(fileobj=stream) as archive:
            archive.extractall(target, filter="data")


def replay(profile, apple, reference, out):
    base = LOCK["apple"]
    ref = LOCK["references"][profile]
    apple = apple.resolve(strict=True)
    reference = reference.resolve(strict=True)
    out = out.resolve()
    check(git(apple, "rev-parse", f"refs/tags/{base['tag']}^{{commit}}"), base["commit"], "Apple tag")
    check(git(reference, "rev-parse", ref["commit"] + "^{commit}"), ref["commit"], "reference")
    out.mkdir()  # Both reference scripts require a new, private directory.
    sources = out / "reference"
    tree = out / "xnu-12377"
    k90 = profile == "k90"
    unpack(reference, ref["commit"], sources, ["xnu26", "xnu/files"] if k90 else [])
    patch_dir = sources / ("xnu26" if k90 else "kernel") / "patches"
    series = (patch_dir / "series").read_bytes()
    check(hashlib.sha256(series).hexdigest(), ref["series_sha256"], "series")
    # The Linux series has several file-selection rules for one patch.
    names = [s.split()[0] for s in series.decode().splitlines() if s.strip() and not s.lstrip().startswith("#")]
    if not k90:
        names = list(dict.fromkeys(names))
    check(len(names), ref["patch_count"], "patch count")
    patches = {p: hashlib.sha256((patch_dir / p).read_bytes()).hexdigest() for p in names}

    if k90:
        command = ["bash", "xnu26/apply.sh", tree]
    else:
        command = ["bash", "kernel/assemble.sh", "--from", apple, tree]
    with (out / "replay.log").open("xb") as log:
        subprocess.run(command, cwd=sources, env={**os.environ, "XNU_URL": str(apple)},
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    check(git(tree, "rev-parse", "HEAD" if k90 else "upstream^{commit}"), base["commit"], "base")
    # K90 leaves its overlay unstaged. Compare all on-disk files, including new files.
    git(tree, "-c", "core.autocrlf=false", "add", "-A", "--", ".")
    result = git(tree, "write-tree")
    check(result, ref["result_tree"], "assembled tree")
    return {"profile": profile, "apple": base["commit"], "reference": ref["commit"],
            "tree": result, "patches": patches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=LOCK["references"])
    parser.add_argument("--apple", required=True, type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path, help="new directory under a local Linux build root")
    args = parser.parse_args()
    # Keep the reference scripts' fetches local and independent of the caller's Git checkout.
    for key in list(os.environ):
        if key.startswith("GIT_"):
            del os.environ[key]
    os.environ.update(GIT_ALLOW_PROTOCOL="file", GIT_NO_REPLACE_OBJECTS="1",
                      GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    try:
        result = replay(args.profile, args.apple, args.reference, args.out)
        (args.out / "replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, subprocess.CalledProcessError, tarfile.TarError) as exc:
        sys.exit(f"replay failed: {exc}")
    print(f"{args.profile}: {len(result['patches'])} patches, tree {result['tree']}")


if __name__ == "__main__":
    main()
