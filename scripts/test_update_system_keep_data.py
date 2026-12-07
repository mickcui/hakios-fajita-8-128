"""Host fault-injection tests for U1/N7 update_system_keep_data.py."""

from pathlib import Path
import struct
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update_system_keep_data as u1  # noqa: E402


def make_fake_apfs(path: Path, size: int = 8192, good_magic: bool = True):
    buf = bytearray(size)
    if good_magic:
        buf[32:36] = b"NXSB"
    path.write_bytes(buf)


def make_fake_boot(path: Path, size: int = 8192, good_magic: bool = True, ver: int = 1):
    buf = bytearray(size)
    if good_magic:
        buf[:8] = b"ANDROID!"
    struct.pack_into("<I", buf, 40, ver)
    path.write_bytes(buf)


def make_fake_hfsx_block(journaled: bool = True, good_magic: bool = True) -> bytes:
    buf = bytearray(4096)
    if good_magic:
        buf[1024:1028] = b"HX\0\5"
    attrs = 0x2000 if journaled else 0
    struct.pack_into(">I", buf, 1024 + 4, attrs)
    struct.pack_into(">I", buf, 1024 + 40, 4096)
    struct.pack_into(">I", buf, 1024 + 44, 5243387)
    return bytes(buf)


class MockFastboot:
    def __init__(self, pre_hfsx: bytes, post_hfsx: bytes, boot_readback: bytes | None = None):
        self.pre_hfsx = pre_hfsx
        self.post_hfsx = post_hfsx
        self.boot_readback = boot_readback
        self.calls = []
        self.hfsx_reads = 0
        self.last_oem = None

    def run(self, *args, serial=None, timeout=120):
        str_args = [str(a) for a in args]
        self.calls.append((serial, str_args))
        if str_args[:2] == ["oem", "readunit"]:
            self.last_oem = "readunit"
        elif str_args[:2] == ["oem", "readpart"]:
            self.last_oem = "readpart"
        elif str_args[0] == "get_staged":
            dst = Path(args[1])
            if self.last_oem == "readunit":
                self.hfsx_reads += 1
                dst.write_bytes(self.pre_hfsx if self.hfsx_reads == 1 else self.post_hfsx)
            elif self.last_oem == "readpart":
                dst.write_bytes(self.boot_readback)
        return "OKAY"


def expect_error(fn, substr):
    try:
        fn()
    except Exception as exc:
        assert substr in str(exc), f"expected {substr!r} in {exc!r}"
        return
    raise AssertionError(f"expected failure containing {substr!r}")


def main():
    with tempfile.TemporaryDirectory(prefix="u1-test-") as d:
        tmp = Path(d)
        good_apfs = tmp / "sys.apfs"
        bad_apfs = tmp / "bad.apfs"
        good_boot = tmp / "boot.img"
        bad_boot = tmp / "bad_boot.img"
        make_fake_apfs(good_apfs, 16384, True)
        make_fake_apfs(bad_apfs, 16384, False)
        make_fake_boot(good_boot, 8192, True, 1)
        make_fake_boot(bad_boot, 8192, False, 1)

        # 1. Fence 1 rejections
        expect_error(lambda: u1.validate_system_apfs(bad_apfs), "missing NXSB")
        expect_error(lambda: u1.validate_boot_image(bad_boot), "missing ANDROID!")

        # 2. Fence 2 & 3 unit checks
        hfsx_good = make_fake_hfsx_block(True, True)
        hfsx_no_jnl = make_fake_hfsx_block(False, True)
        hfsx_corrupt = bytearray(hfsx_good)
        hfsx_corrupt[1024 + 50] ^= 1
        assert u1.validate_hfsx_header(hfsx_good)["signature"] == "HXv5"
        expect_error(lambda: u1.validate_hfsx_header(hfsx_no_jnl), "not journaled")
        expect_error(lambda: u1.verify_hfsx_unchanged(hfsx_good, bytes(hfsx_corrupt)), "HFSX header changed")

        # 3. Default DRY-RUN emits ZERO fastboot calls
        fb_dry = MockFastboot(hfsx_good, hfsx_good, good_boot.read_bytes())
        rep_dry = u1.execute_update(
            system_apfs=good_apfs, boot_img=good_boot, loader_img=None,
            evidence_dir=tmp / "dry", apply=False, allow_up_to_12g=False, fb=fb_dry,
        )
        assert rep_dry["status"] == "DRY_RUN_PASS" and fb_dry.calls == []

        # 4. APPLY aborts BEFORE darwinstart if Fence 2 (+12 GiB HFSX) is missing/invalid
        fb_bad_pre = MockFastboot(make_fake_hfsx_block(True, False), hfsx_good)
        expect_error(
            lambda: u1.execute_update(
                system_apfs=good_apfs, boot_img=None, loader_img=None,
                evidence_dir=tmp / "bad-pre", apply=True, allow_up_to_12g=False, fb=fb_bad_pre, piece_bytes=8192,
            ),
            "invalid HFSX v5 signature",
        )
        assert not any("darwinstart" in c[1] for c in fb_bad_pre.calls)

        # 5. APPLY catches Fence 3 corruption after darwinfinish
        fb_bad_post = MockFastboot(hfsx_good, bytes(hfsx_corrupt))
        expect_error(
            lambda: u1.execute_update(
                system_apfs=good_apfs, boot_img=None, loader_img=None,
                evidence_dir=tmp / "bad-post", apply=True, allow_up_to_12g=False, fb=fb_bad_post, piece_bytes=8192,
            ),
            "HFSX header changed",
        )

        # 6. APPLY aborts before set_active a if boot_a readback mismatches
        fb_bad_boot = MockFastboot(hfsx_good, hfsx_good, b"\0" * 8192)
        expect_error(
            lambda: u1.execute_update(
                system_apfs=None, boot_img=good_boot, loader_img=None,
                evidence_dir=tmp / "bad-boot", apply=True, allow_up_to_12g=False, fb=fb_bad_boot,
            ),
            "boot_a readback mismatch",
        )
        assert not any("set_active" in c[1] for c in fb_bad_boot.calls)

        # 7. APPLY happy path: verifies exact Stage 3 + boot_a sequence, zero gptwrite/flash darwin/boot_b
        fb_ok = MockFastboot(hfsx_good, hfsx_good, good_boot.read_bytes())
        rep_ok = u1.execute_update(
            system_apfs=good_apfs, boot_img=good_boot, loader_img=None,
            evidence_dir=tmp / "ok", apply=True, allow_up_to_12g=False, fb=fb_ok, piece_bytes=8192,
        )
        assert rep_ok["status"] == "APPLY_PASS"
        assert rep_ok["fences"]["fence3_hfsx_after"]["unchanged"] is True
        flat = [" ".join(c[1]) for c in fb_ok.calls]
        assert not any("gptwrite" in s or "flash darwin" in s or "boot_b" in s for s in flat)
        assert sum("oem darwinpiece" in s for s in flat) == 2
        assert any("flash boot_a" in s for s in flat) and any("set_active a" in s for s in flat)

    print("U1/N7 update_system_keep_data fault-injection tests: 7/7 PASS")


if __name__ == "__main__":
    main()
