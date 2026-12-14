#!/usr/bin/env python3
"""Check the split 23G90 dyld cache directly on a read-only SystemOS APFS image."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import mmap
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile


# Apple dyld: include/mach-o/dyld_cache_format.h. Only the pinned v1 arm64e layout.
CACHE = "/System/Library/Caches/com.apple.dyld/dyld_shared_cache_arm64e"
MAGIC = b"dyld_v1  arm64e\0"
PAGE = 16384
LOCK = json.loads(Path(__file__).with_name("inputs.json").read_text(encoding="utf-8"))["donor"]


def check(ok, field):
    if not ok:
        raise ValueError(field)


def table(data, offset, count, fmt):
    record = struct.Struct("<" + fmt)
    check(offset >= 0x1C8 and 0 < count <= (len(data) - offset) // record.size,
          f"invalid {fmt} table at {offset}, count {count}")
    for n in range(count):
        yield record.unpack_from(data, offset + record.size * n)


def cache_index(data):
    check(data[:16] == MAGIC, "main cache architecture")
    base, size, slide = struct.unpack_from("<QQQ", data, 0xE0)
    check(base % PAGE == size % PAGE == slide % PAGE == 0 and size > 0, "region alignment")
    offset, count = struct.unpack_from("<II", data, 0x188)
    files = {"": (bytes(data[0x58:0x68]), 0)}
    for uuid, vmoff, name in table(data, offset, count, "16sQ32s"):
        suffix = name.split(b"\0", 1)[0].decode("ascii")
        check(re.fullmatch(r"\.\d+(?:\.[a-z]+)?", suffix) and suffix not in files,
              "unexpected or duplicate subcache suffix")
        check(0 < vmoff < size and vmoff % PAGE == 0, "subcache offset")
        files[suffix] = uuid, vmoff
    check(len({uuid for uuid, _ in files.values()}) == len(files), "duplicate cache UUID")
    offset, count = struct.unpack_from("<II", data, 0x1C0)
    images = {}
    for addr, _, _, pos, _ in table(data, offset, count, "QQQII"):
        end = data.find(b"\0", pos, pos + 4096)
        check(0 <= pos < end and data[pos:pos+1] == b"/", "invalid image name")
        path = data[pos:end].decode("utf-8")
        check(path not in images, f"duplicate image path {path}")
        images[path] = addr
    return base, size, slide, files, images


def cache_file(data, uuid, address):
    check(data[:16] == MAGIC, "architecture")
    check(data[0x58:0x68] == uuid, "UUID mismatch")
    sig, length = struct.unpack_from("<QQ", data, 0x28)
    check(length > 0 and sig + length == len(data), "signature extent")
    plain = list(table(data, *struct.unpack_from("<II", data, 0x10), "QQQII"))
    extended = table(data, *struct.unpack_from("<II", data, 0x138), "6QII")
    check(plain[0][0] == address, "first mapping VM offset")
    ranges = []
    for original, record in zip(plain, extended, strict=True):
        addr, size, off, so, ss, flags, maximum, initial = record
        check(original == (addr, size, off, maximum, initial), "mapping tables disagree")
        check(addr % PAGE == size % PAGE == off % PAGE == 0, "mapping alignment")
        check(size > 0 and off + size <= sig, "mapping beyond data")
        if ss:
            check(so > 0 and ss >= 24 and so + ss <= sig, "slide info extent")
            version, page, pages = struct.unpack_from("<III", data, so)
            check(version == 5 and page == PAGE, "slide version or page size")
            check(pages * page == size and 24 + 2 * pages <= ss, "slide page count")
        else:
            check(so == 0, "slide offset without data")
        ranges.append((addr, addr + size, bool(ss)))
    return ranges


@contextmanager
def read_cache(tool, volume, suffix):
    # apfs-tool's ls shows the data fork size, which can be zero for decmpfs.
    # Use the decompressed stream. Keep only one member at a time, never mount.
    with tempfile.TemporaryFile() as out:
        subprocess.run([tool, "cat", volume, CACHE + suffix], check=True, stdout=out, timeout=180)
        check(out.tell() > 0, "empty cache member")
        with mmap.mmap(out.fileno(), 0, access=mmap.ACCESS_READ) as data:
            yield data


def verify(tool, volume):
    expected = LOCK["components"]["Cryptex1,SystemOS"]
    before = volume.stat()
    check(before.st_size == expected["apfs_bytes"], "SystemOS APFS length")
    with volume.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    check(digest == expected["apfs_sha256"], "SystemOS APFS SHA-256")
    with read_cache(tool, volume, "") as main:
        base, size, slide, files, images = cache_index(main)
        symbols_uuid = main[0x190:0x1A0]
    members, ranges = {}, []
    for suffix, (uuid, vmoff) in files.items():
        try:
            with read_cache(tool, volume, suffix) as data:
                maps = cache_file(data, uuid, base + vmoff)
                ranges.extend(maps)
                members[suffix or "main"] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                                                uuid=uuid.hex(), vm_offset=vmoff, maps=len(maps))
        except (ValueError, struct.error) as exc:
            raise ValueError(f"{CACHE}{suffix}: {exc}") from exc
    end = base
    for start, limit, _ in sorted(ranges):
        check(end <= start < limit <= base + size, "overlapping or out-of-region mappings")
        end = limit
    for path, addr in images.items():
        check(any(start <= addr < limit for start, limit, _ in ranges), f"unmapped image {path}")
    with read_cache(tool, volume, ".symbols") as data:
        check(data[:16] == MAGIC and data[0x58:0x68] == symbols_uuid, "symbols UUID")
        symbols = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), uuid=symbols_uuid.hex())
    after = volume.stat()
    check((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) ==
          (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns), "SystemOS changed")
    return dict(scope="static_cache_layout", build=LOCK["build"], systemos_sha256=digest,
                cache=CACHE, base=base, region_bytes=size, max_slide=slide, span_bytes=end-base,
                mapped_bytes=sum(b-a for a, b, _ in ranges), mappings=len(ranges),
                slide_v5_16k_mappings=sum(slid for _, _, slid in ranges),
                subcaches=len(files)-1, image_count=len(images), members=members,
                symbols=symbols, images=sorted(images))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--systemos", type=Path, required=True, help="decoded raw APFS volume")
    parser.add_argument("--apfs-tool", type=Path, required=True, help="trusted HakiOS host reader")
    args = parser.parse_args()
    try:
        result = verify(args.apfs_tool.resolve(strict=True), args.systemos.resolve(strict=True))
    except (OSError, ValueError, struct.error, subprocess.SubprocessError) as exc:
        sys.exit(f"cache verification failed: {exc}")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
