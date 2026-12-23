import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.apkm_resource_audit import audit_batch, audit_resource_apk, classify_split, sha256_bytes


def _len8(value):
    if value >= 128:
        raise ValueError
    return bytes([value])


def _manifest(package="io.github.mojealterego.chatplus", split="config.pl"):
    strings = ["manifest", "package", package, "split", split, "versionCode"]
    payload = bytearray()
    offsets = []
    for value in strings:
        encoded = value.encode("utf-8")
        offsets.append(len(payload))
        payload += _len8(len(value)) + _len8(len(encoded)) + encoded + b"\x00"
    count, header_size = len(strings), 28
    strings_start = header_size + count * 4
    pool_size = strings_start + len(payload)
    pool = bytearray(struct.pack("<HHIIIIII", 0x0001, header_size, pool_size,
                                 count, 0, 0x100, strings_start, 0))
    pool += b"".join(struct.pack("<I", offset) for offset in offsets)
    pool += payload
    attr_start, attr_size, attr_count = 20, 20, 3
    element_size = 16 + attr_start + attr_size * attr_count
    element = bytearray(struct.pack("<HHIII", 0x0102, 16, element_size, 1, 0xFFFFFFFF))
    element += struct.pack("<IIHHHHHH", 0xFFFFFFFF, 0, attr_start,
                           attr_size, attr_count, 0, 0, 0)
    element += struct.pack("<IIIHBBI", 0xFFFFFFFF, 1, 2, 8, 0, 0x03, 2)
    element += struct.pack("<IIIHBBI", 0xFFFFFFFF, 3, 4, 8, 0, 0x03, 4)
    element += struct.pack("<IIIHBBI", 0xFFFFFFFF, 5, 0xFFFFFFFF, 8, 0, 0x10, 2632129)
    doc_size = 8 + len(pool) + len(element)
    return struct.pack("<HHI", 0x0003, 8, doc_size) + pool + element


class SplitClassificationTests(unittest.TestCase):
    def test_locale_splits(self):
        for code in ("ar", "de", "en", "es", "et", "fi", "fr", "hi", "hu", "in", "it", "iw", "ja", "ko", "ms", "nl", "pl", "pt", "ru", "sv", "th", "tr", "uk", "vi", "zh"):
            self.assertEqual(classify_split(f"config.{code}"), ("locale", code))

    def test_density_splits(self):
        for dpi in ("ldpi", "mdpi", "tvdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"):
            self.assertEqual(classify_split(f"config.{dpi}"), ("density", dpi))

    def test_abi_splits(self):
        expected = {
            "x86": "x86",
            "x86_64": "x86_64",
            "arm64-v8a": "arm64-v8a",
            "arm64_v8a": "arm64-v8a",
            "armeabi-v7a": "armeabi-v7a",
            "armeabi_v7a": "armeabi-v7a",
        }
        for qualifier, normalized in expected.items():
            self.assertEqual(classify_split(f"config.{qualifier}"), ("abi", normalized))

    def test_non_config_splits(self):
        self.assertEqual(classify_split("base"), ("base", None))
        self.assertEqual(classify_split(None), ("unknown", None))

    def test_sha256_is_stable(self):
        self.assertEqual(sha256_bytes(b"abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")


class ResourceApkTests(unittest.TestCase):
    def test_valid_configuration_apk(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            apk = Path(temp_dir) / "split_config.pl.apk"
            with zipfile.ZipFile(apk, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr("AndroidManifest.xml", _manifest())
                archive.writestr("resources.arsc", b"table")
                archive.writestr("stamp-cert-sha256", bytes(range(32)))
            result = audit_resource_apk(apk)
            self.assertEqual(result["status"], "WARN")
            self.assertEqual(result["metadata"]["package"], "io.github.mojealterego.chatplus")
            self.assertEqual(result["classification"], "locale")
            self.assertEqual(result["qualifier"], "pl")
            self.assertEqual(result["zip"]["crc"], "ok")

    def test_batch_marks_missing_base_as_incomplete(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            apk = Path(temp_dir) / "split_config.pl.apk"
            with zipfile.ZipFile(apk, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr("AndroidManifest.xml", _manifest())
                archive.writestr("resources.arsc", b"table")
                archive.writestr("stamp-cert-sha256", bytes(range(32)))
            report = audit_batch([apk])
            self.assertEqual(report["summary"]["batch_status"], "INCOMPLETE")
            self.assertEqual(report["group_findings"][0]["code"], "base_apk_missing")


if __name__ == "__main__":
    unittest.main()
