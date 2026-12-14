#!/usr/bin/env python3
"""Small synthetic IPSW tests. Run with python3 -I -B scripts/ios26/test_inputs.py."""
import copy
import hashlib
from pathlib import Path
import plistlib
import struct
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_cache
import verify_ipsw


class DonorTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.ipsw"
        self.lock = copy.deepcopy(verify_ipsw.LOCK)
        self.payload = {}
        files = {}
        for name, component in self.lock["components"].items():
            data = name.encode()
            self.payload[component["path"]] = data
            component.update(bytes=len(data), crc32=f"{zlib.crc32(data):08x}",
                             sha256=hashlib.sha256(data).hexdigest())
            files[name] = {"Info": {"Path": component["path"]},
                           "Digest": bytes.fromhex(component["manifest_digest"])}
        self.identity = {
            "Info": {"Variant": self.lock["variant"], "DeviceClass": self.lock["target"].lower()},
            "Ap,Target": self.lock["target"], "Ap,ProductType": self.lock["product"],
            "UniqueBuildID": bytes.fromhex(self.lock["unique_build_id"]), "Manifest": files,
        }
        self.identities = [self.identity]

    def make_archive(self, duplicate=None):
        data = plistlib.dumps({"BuildIdentities": self.identities,
                               "ProductVersion": self.lock["version"],
                               "ProductBuildVersion": self.lock["build"],
                               "SupportedProductTypes": [self.lock["product"]]})
        self.lock.update(manifest_bytes=len(data), manifest_sha256=hashlib.sha256(data).hexdigest())
        with zipfile.ZipFile(self.path, "w", compression=zipfile.ZIP_DEFLATED) as out:
            out.writestr("BuildManifest.plist", data)
            for path, payload in self.payload.items():
                out.writestr(path, payload)
            if duplicate:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    out.writestr(duplicate, self.payload[duplicate])
        self.lock.update(ipsw_bytes=self.path.stat().st_size,
                         ipsw_sha256=hashlib.sha256(self.path.read_bytes()).hexdigest())
        return data

    def verify(self):
        return verify_ipsw.verify_file(self.path, lock=self.lock)

    def test_stream_and_manifest_scopes(self):
        other = copy.deepcopy(self.identity)
        other["Info"]["Variant"] = "Customer Upgrade Install (IPSW)"
        self.identities.insert(0, other)
        data = self.make_archive()
        partial = verify_ipsw.verify_manifest(data, self.lock)
        self.assertEqual(partial["scope"], "manifest_only")
        self.assertNotIn("ipsw_sha256", partial)
        full = self.verify()
        self.assertEqual(full["identity_index"], 1)
        self.assertEqual(full["scope"], "ipsw_and_three_members")
        for role, info in self.lock["components"].items():
            expected = hashlib.sha256(self.payload[info["path"]]).hexdigest()
            self.assertEqual(full["components"][role]["sha256"], expected)

    def test_incomplete_or_corrupt_archive(self):
        self.make_archive()
        data = self.path.read_bytes()
        self.path.write_bytes(data[:-1])
        with self.assertRaisesRegex(ValueError, "IPSW length"):
            self.verify()
        self.path.write_bytes(b"X" + data[1:])
        with self.assertRaisesRegex(ValueError, "IPSW SHA-256"):
            self.verify()

    def test_ambiguous_identity(self):
        self.identities.append(self.identity)
        self.make_archive()
        with self.assertRaisesRegex(ValueError, "matching BuildIdentities"):
            self.verify()

    def test_no_component_fallback(self):
        other = copy.deepcopy(self.identity)
        other["Info"]["Variant"] = "Research Customer Erase Install (IPSW)"
        self.identities.append(other)
        del self.identity["Manifest"]["Cryptex1,AppOS"]
        self.make_archive()
        with self.assertRaisesRegex(KeyError, "AppOS"):
            self.verify()

    def test_wrong_board(self):
        self.identity["Info"]["DeviceClass"] = "v53ap"
        self.make_archive()
        with self.assertRaisesRegex(ValueError, "matching BuildIdentities"):
            self.verify()

    def test_mismatched_component_digest(self):
        self.identity["Manifest"]["OS"]["Digest"] = bytes(48)
        self.make_archive()
        with self.assertRaisesRegex(ValueError, "OS Digest"):
            self.verify()

    def test_duplicate_zip_member(self):
        self.make_archive(duplicate=self.lock["components"]["OS"]["path"])
        with self.assertRaisesRegex(ValueError, "OS member count"):
            self.verify()

    def test_crc_of_wrong_payload(self):
        self.payload[self.lock["components"]["OS"]["path"]] = b"XX"
        self.make_archive()
        with self.assertRaisesRegex(ValueError, "OS CRC32"):
            self.verify()

    def test_raw_hash_checked_even_with_valid_crc_and_manifest(self):
        data = self.make_archive()
        for role, info in self.lock["components"].items():
            with self.subTest(role=role):
                self.lock["components"][role] = dict(info, sha256="0" * 64)
                self.assertEqual(verify_ipsw.verify_manifest(data, self.lock)["scope"], "manifest_only")
                with self.assertRaisesRegex(ValueError, f"{role} member SHA-256"):
                    self.verify()
                self.lock["components"][role] = info

    def test_incomplete_lock_cannot_claim_three_members(self):
        self.make_archive()
        del self.lock["components"]["Cryptex1,SystemOS"]
        with self.assertRaisesRegex(ValueError, "locked components"):
            self.verify()

    def test_manifest_cli_rejects_invalid_data(self):
        self.path.write_bytes(b"not a manifest")
        result = subprocess.run([sys.executable, "-I", "-B", verify_ipsw.__file__,
                                 "--manifest", self.path], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("manifest length", result.stderr)
        self.assertEqual(result.stdout, "")


class CacheTest(unittest.TestCase):
    def setUp(self):
        page = verify_cache.PAGE
        self.uuid = b"M" * 16
        self.base = 0x180000000
        self.data = bytearray(2 * page)
        self.data[:16] = verify_cache.MAGIC
        self.data[0x58:0x68] = self.uuid
        pack = struct.pack_into
        pack("<II", self.data, 0x10, 0x228, 1)
        pack("<QQ", self.data, 0x28, page, page)
        pack("<QQQ", self.data, 0xE0, self.base, 2 * page, 0)
        pack("<II", self.data, 0x138, 0x260, 1)
        pack("<II", self.data, 0x188, 0x300, 1)
        pack("<II", self.data, 0x1C0, 0x380, 1)
        pack("<QQQII", self.data, 0x228, self.base, page, 0, 5, 5)
        pack("<6QII", self.data, 0x260, self.base, page, 0, 0x400, 26, 0, 5, 5)
        pack("<16sQ32s", self.data, 0x300, b"S" * 16, page, b".01")
        pack("<QQQII", self.data, 0x380, self.base + 4096, 0, 0, 0x3C0, 0)
        pack("<16s", self.data, 0x3C0, b"/test.dylib")
        pack("<III", self.data, 0x400, 5, page, 1)

    def test_split_cache(self):
        base, size, slide, files, images = verify_cache.cache_index(self.data)
        self.assertEqual((base, size, slide), (self.base, 32768, 0))
        self.assertEqual(files[".01"], (b"S" * 16, 16384))
        self.assertEqual(images, {"/test.dylib": self.base + 4096})
        self.assertEqual(verify_cache.cache_file(self.data, self.uuid, base),
                         [(base, base + 16384, True)])

    def test_wrong_subcache(self):
        with self.assertRaisesRegex(ValueError, "UUID mismatch"):
            verify_cache.cache_file(self.data, b"S" * 16, self.base)
        with self.assertRaisesRegex(ValueError, "VM offset"):
            verify_cache.cache_file(self.data, self.uuid, self.base + 16384)

    def test_bad_mapping_or_slide(self):
        for offset, value, error in [(0x268, 4096, "disagree"), (0x278, 32768, "extent"),
                                     (0x400, 3, "version"), (0x404, 4096, "page size"),
                                     (0x408, 2, "page count")]:
            with self.subTest(offset=offset):
                data = self.data.copy()
                struct.pack_into("<I", data, offset, value)
                with self.assertRaisesRegex(ValueError, error):
                    verify_cache.cache_file(data, self.uuid, self.base)

    def test_bad_file_or_image_table(self):
        for offset, value, error in [(0x188, 32760, "invalid"), (0x398, 0xFFFFFFFF, "image name")]:
            data = self.data.copy()
            struct.pack_into("<I", data, offset, value)
            with self.assertRaisesRegex(ValueError, error):
                verify_cache.cache_index(data)
        struct.pack_into("<32s", self.data, 0x318, b"../invalid")
        with self.assertRaisesRegex(ValueError, "suffix"):
            verify_cache.cache_index(self.data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
