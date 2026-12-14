#!/usr/bin/env python3
"""Verify the local 23G90 donor or just its BuildManifest. Never extracts or mounts images."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import sys
import zipfile


LOCK = json.loads(Path(__file__).with_name("inputs.json").read_text(encoding="utf-8"))["donor"]
ROLES = ("OS", "Cryptex1,SystemOS", "Cryptex1,AppOS")


def require(actual, expected, name):
    if actual != expected:
        raise ValueError(f"{name}: expected {expected!r}, got {actual!r}")


def verify_manifest(data, lock):
    require(len(data), lock["manifest_bytes"], "manifest length")
    digest = hashlib.sha256(data).hexdigest()
    require(digest, lock["manifest_sha256"], "manifest SHA-256")
    manifest = plistlib.loads(data)
    require(manifest["ProductVersion"], lock["version"], "ProductVersion")
    require(manifest["ProductBuildVersion"], lock["build"], "ProductBuildVersion")
    require(manifest["SupportedProductTypes"], [lock["product"]], "SupportedProductTypes")

    # Several identities share the file names. Select a single production identity first.
    matches = [(i, entry) for i, entry in enumerate(manifest["BuildIdentities"])
               if entry["Info"]["DeviceClass"] == lock["target"].lower()
               and entry["Info"]["Variant"] == lock["variant"]]
    require(len(matches), 1, "matching BuildIdentities")
    index, entry = matches[0]
    require(entry["Ap,ProductType"], lock["product"], "Ap,ProductType")
    require(entry["Ap,Target"], lock["target"], "Ap,Target")
    require(entry["UniqueBuildID"].hex(), lock["unique_build_id"], "UniqueBuildID")
    paths = {}
    require(sorted(lock["components"]), sorted(ROLES), "locked components")
    for role in ROLES:
        expected = lock["components"][role]
        component = entry["Manifest"][role]
        paths[role] = component["Info"]["Path"]
        require(paths[role], expected["path"], f"{role} path")
        # Apple's digest identifies the manifest entry. It isn't a raw file SHA-256.
        require(component["Digest"].hex(), expected["manifest_digest"], f"{role} Digest")
    return {"scope": "manifest_only", "product": lock["product"], "build": lock["build"],
            "target": lock["target"], "manifest_sha256": digest, "identity_index": index,
            "variant": lock["variant"], "unique_build_id": lock["unique_build_id"], "paths": paths}


def verify_file(path, manifest_only=False, lock=LOCK):
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        if manifest_only:
            require(before.st_size, lock["manifest_bytes"], "manifest length")
            return verify_manifest(stream.read(lock["manifest_bytes"]), lock)
        require(before.st_size, lock["ipsw_bytes"], "IPSW length")
        archive_hash = hashlib.file_digest(stream, "sha256").hexdigest()
        require(archive_hash, lock["ipsw_sha256"], "IPSW SHA-256")
        stream.seek(0)
        with zipfile.ZipFile(stream) as archive:
            names = archive.namelist()
            require(names.count("BuildManifest.plist"), 1, "BuildManifest.plist count")
            info = archive.getinfo("BuildManifest.plist")
            require(info.file_size, lock["manifest_bytes"], "manifest length")
            report = verify_manifest(archive.read(info), lock)
            components = {}
            for role, path_in_zip in report["paths"].items():
                expected = lock["components"][role]
                require(names.count(path_in_zip), 1, f"{role} member count")
                info = archive.getinfo(path_in_zip)
                require(info.file_size, expected["bytes"], f"{role} bytes")
                require(f"{info.CRC:08x}", expected["crc32"], f"{role} CRC32")
                with archive.open(info) as member:
                    # Streaming to EOF also makes zipfile verify the actual CRC.
                    sha256 = hashlib.file_digest(member, "sha256").hexdigest()
                require(sha256, expected["sha256"], f"{role} member SHA-256")
                components[role] = {"bytes": info.file_size, "sha256": sha256}
        after = os.fstat(stream.fileno())
        require((after.st_size, after.st_mtime_ns), (before.st_size, before.st_mtime_ns),
                "IPSW changed during verification")
        return {**report, "scope": "ipsw_and_three_members", "ipsw_sha256": archive_hash,
                "components": components}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--ipsw", type=Path, help="complete local IPSW")
    group.add_argument("--manifest", type=Path, help="standalone BuildManifest.plist, metadata only")
    args = parser.parse_args()
    try:
        report = verify_file(args.ipsw or args.manifest, manifest_only=args.manifest is not None)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, plistlib.InvalidFileException) as exc:
        sys.exit(f"donor verification failed: {exc}")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
