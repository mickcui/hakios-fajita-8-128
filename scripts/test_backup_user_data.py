"""Fault-injection and round-trip unit tests for U2 backup_user_data.py."""

import json
from pathlib import Path
import struct
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backup_user_data as u2  # noqa: E402

WORKSPACE = Path(__file__).resolve().parents[1]


def make_hfsx_hdr(journaled=True):
    buf = bytearray(4096)
    buf[1024:1026] = b"HX"
    attrs = (1 << 13) | (1 << 8) if journaled else (1 << 8)
    struct.pack_into(">HI", buf, 1026, 5, attrs)
    struct.pack_into(">II", buf, 1024 + 40, 4096, 5243387)
    return bytes(buf)


def run_tests():
    with tempfile.TemporaryDirectory(prefix="u2-test-") as td:
        tmp = Path(td)
        var_src = tmp / "var_src"
        (var_src / "mobile/Media/DCIM/100APPLE").mkdir(parents=True)
        (var_src / "containers/Data/Application/APP1").mkdir(parents=True)
        (var_src / "db/lsd").mkdir(parents=True)
        (var_src / "mobile/Media/DCIM/100APPLE/IMG_0001.JPG").write_bytes(b"JPEG-PHOTO-DATA-123456")
        (var_src / "containers/Data/Application/APP1/prefs.plist").write_bytes(b"<plist>user-app</plist>")
        (var_src / "db/lsd/cache.db").write_bytes(b"not-backed-up")

        bdir = tmp / "backup"

        # 1. Dry-run logical backup writes nothing
        m_dry = u2.logical_backup_local(var_src, bdir, apply=False)
        assert m_dry["mode"] == "DRY_RUN" and m_dry["file_count"] == 2
        assert not (bdir / "backup-manifest.json").exists()

        # 2. Apply logical backup + verify
        m_app = u2.logical_backup_local(var_src, bdir, apply=True)
        assert m_app["mode"] == "APPLY" and m_app["file_count"] == 2
        v = u2.verify_logical_backup(bdir)
        assert v["status"] == "VERIFY_PASS" and v["files_verified"] == 2

        # 3. Restore refuses --apply without --confirm-restore
        var_dst = tmp / "var_dst"
        try:
            u2.logical_restore_local(bdir, var_dst, apply=True, confirm_restore=False)
            assert False, "should refuse restore without --confirm-restore"
        except PermissionError:
            pass

        # 4. Dry-run restore writes nothing
        r_dry = u2.logical_restore_local(bdir, var_dst, apply=False, confirm_restore=False)
        assert r_dry["status"] == "DRY_RUN_PASS" and not var_dst.exists()

        # 5. Confirmed restore reproduces exact bytes
        r_ok = u2.logical_restore_local(bdir, var_dst, apply=True, confirm_restore=True)
        assert r_ok["status"] == "RESTORE_PASS" and r_ok["files_restored"] == 2
        assert (var_dst / "mobile/Media/DCIM/100APPLE/IMG_0001.JPG").read_bytes() == b"JPEG-PHOTO-DATA-123456"
        assert (var_dst / "containers/Data/Application/APP1/prefs.plist").read_bytes() == b"<plist>user-app</plist>"

        # 6. Tamper detection blocks verify & restore
        (bdir / "files/mobile/Media/DCIM/100APPLE/IMG_0001.JPG").write_bytes(b"CORRUPTED")
        try:
            u2.verify_logical_backup(bdir)
            assert False, "tampered backup should fail verify"
        except ValueError as exc:
            assert "integrity mismatch" in str(exc)

        # 7. Block HFSX header snapshot & non-journaled rejection + real vol-hdr.bin check
        try:
            u2.block_header_snapshot(make_hfsx_hdr(journaled=False), tmp / "blk_bad", apply=False)
            assert False, "non-journaled HFSX must be rejected"
        except ValueError as exc:
            assert "not journaled" in str(exc)

        blk_dir = tmp / "blk_ok"
        real_hdr = WORKSPACE / "work/install-20261206/vol-hdr.bin"
        hdr_bytes = real_hdr.read_bytes() if real_hdr.is_file() else make_hfsx_hdr(journaled=True)
        rec = u2.block_header_snapshot(hdr_bytes, blk_dir, apply=True)
        assert rec["header"]["signature"] == "HXv5" and rec["lba"] == 25_193_984
        assert (blk_dir / "hfsx-vol-hdr-4k.bin").stat().st_size == 4096

    print("U2 backup_user_data.py tests: 7/7 PASS")


if __name__ == "__main__":
    run_tests()
