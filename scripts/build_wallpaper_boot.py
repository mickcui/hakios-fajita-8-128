#!/usr/bin/env python3
"""Build a local fajita boot candidate that reports the panel's native scanout to iOS."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import struct
import subprocess
import sys
import tempfile
import zlib


KERNEL = Path(__file__).resolve().parents[1] / "hakios-xnu-kernel"
PAGE = 4096
NATIVE_ARGS = ("fbwidth=0", "fbheight=0", "fbscale=3")


def android_id(uboot, hkub):
    digest = hashlib.sha1()
    for data in (uboot, hkub, b"", b""):
        digest.update(data)
        digest.update(struct.pack("<I", len(data)))
    return digest.digest().ljust(32, b"\0")


def unpack_boot(image, parse_payload):
    if image[:8] != b"ANDROID!" or len(image) <= PAGE:
        raise ValueError("not an Android boot image")
    kernel_size, _, ramdisk_size, _, second_size, _, _, page, version = struct.unpack_from("<9I", image, 8)
    if (second_size, page, version) != (0, PAGE, 1) or struct.unpack_from("<I", image, 1632)[0]:
        raise ValueError("expected the fajita Android v1 image without second stage or recovery DTBO")
    start = PAGE + ((kernel_size + PAGE - 1) // PAGE) * PAGE
    uboot, hkub = image[PAGE:PAGE + kernel_size], image[start:start + ramdisk_size]
    if (len(image) != start + len(hkub) + (-len(hkub) % PAGE) or len(hkub) != ramdisk_size
            or image[576:608] != android_id(uboot, hkub)):
        raise ValueError("invalid Android image size or digest")
    if struct.unpack_from("<4sIII", hkub) != (b"HKUB", 1, 2, 80):
        raise ValueError("expected the installed r17 HKUB payload and loader")
    pieces = {}
    for i in range(2):
        raw_name, offset, size, crc, reserved = struct.unpack_from("<16sIIII", hkub, 16 + 32 * i)
        data = hkub[offset:offset + size]
        if reserved or offset < PAGE or offset % PAGE or len(data) != size or zlib.crc32(data) != crc:
            raise ValueError("invalid HKUB item")
        pieces[raw_name.rstrip(b"\0").decode("ascii")] = data
    if set(pieces) != {"payload", "loader"}:
        raise ValueError("unexpected HKUB entries")
    entries = parse_payload(pieces["payload"])
    if (entries["loader.efi"] != pieces["loader"] or entries["installed"] != b"1\0"
            or entries["rdsrc"] != b"darwin\0"):
        raise ValueError("not the paired installed darwin payload")
    return uboot, pieces["loader"], entries


def build(baseline, expected_sha, output, static_fallback):
    original = baseline.read_bytes()
    if hashlib.sha256(original).hexdigest() != expected_sha:
        raise ValueError("baseline SHA-256 mismatch")
    parse_payload = runpy.run_path(str(KERNEL / "tools/fajita-health-payload.py"))["parse_payload"]
    build_hkub = runpy.run_path(str(KERNEL / "tools/mkubootimg.py"))["container"]
    uboot, loader, entries = unpack_boot(original, parse_payload)
    args = entries["cmdline"].decode("ascii").removesuffix("\0")
    if any(word.partition("=")[0] in {"fbscale", "fbwidth", "fbheight", "fbsubtype", "wallpaper_freeze"}
           for word in args.split()):
        raise ValueError("baseline already supplies display or wallpaper overrides")
    extra = (*NATIVE_ARGS, "wallpaper_freeze=1") if static_fallback else NATIVE_ARGS
    expected = {**entries, "cmdline": (args + " " + " ".join(extra)).encode("ascii") + b"\0"}

    with tempfile.TemporaryDirectory(prefix="hakios-wallpaper-boot-") as temp:
        work = Path(temp)
        cmd = [sys.executable, "-I", str(KERNEL / "xnuloader/mkpayload.py"), "--no-version",
               "-o", str(work / "payload")]
        for key, data in expected.items():
            path = work / key
            path.write_bytes(data)
            cmd.append(f"{key}={path}")
        subprocess.run(cmd, check=True)
        hkub = build_hkub([("payload", (work / "payload").read_bytes()), ("loader", loader)])

    header = bytearray(original[:PAGE])
    struct.pack_into("<I", header, 16, len(hkub))
    header[576:608] = android_id(uboot, hkub)
    image = header + uboot + b"\0" * (-len(uboot) % PAGE) + hkub
    if len(image) > 64 * 1024 * 1024 or unpack_boot(image, parse_payload) != (uboot, loader, expected):
        raise ValueError("the repacked boot candidate did not round-trip")
    with tempfile.TemporaryDirectory(prefix=".wallpaper-boot-", dir=output.parent) as temp:
        ready = Path(temp) / output.name
        ready.write_bytes(image)
        output.hardlink_to(ready)
    return {"baseline_sha256": expected_sha, "candidate_sha256": hashlib.sha256(image).hexdigest(),
            "bytes": len(image), "added_arguments": list(extra), "verified_unchanged": sorted(entries.keys() - {"cmdline"}),
            "status": "OFFLINE_ONLY"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--baseline-sha256", required=True)
    parser.add_argument("--static-fallback", action="store_true", help="enable the existing SpringBoard static diagnostic")
    args = parser.parse_args()
    print(json.dumps(build(args.baseline, args.baseline_sha256.lower(), args.output, args.static_fallback), indent=2))


if __name__ == "__main__":
    main()
