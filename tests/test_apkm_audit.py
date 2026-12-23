import struct
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.apkm_audit import (
    AuditError,
    _decode_length8,
    _decode_length16,
    _parse_elf,
    audit_apk,
    parse_binary_manifest,
)


def _short_len8(value: int) -> bytes:
    if value >= 0x80:
        raise ValueError("test helper supports one-byte lengths only")
    return bytes([value])


def _make_manifest() -> bytes:
    strings = ["manifest", "package", "com.example.chatplus", "split", "config.test"]
    payload = bytearray()
    offsets = []
    for value in strings:
        encoded = value.encode("utf-8")
        offsets.append(len(payload))
        payload += _short_len8(len(value)) + _short_len8(len(encoded)) + encoded + b"\x00"

    count = len(strings)
    header_size = 28
    strings_start = header_size + count * 4
    string_pool_size = strings_start + len(payload)
    pool = bytearray(struct.pack(
        "<HHIIIIII", 0x0001, header_size, string_pool_size, count, 0, 0x100, strings_start, 0
    ))
    pool += b"".join(struct.pack("<I", offset) for offset in offsets)
    pool += payload

    attribute_start = 20
    attribute_size = 20
    attribute_count = 2
    element_size = 16 + attribute_start + attribute_size * attribute_count
    element = bytearray(struct.pack("<HHIII", 0x0102, 16, element_size, 1, 0xFFFFFFFF))
    element += struct.pack("<IIHHHHHH", 0xFFFFFFFF, 0, attribute_start,
                           attribute_size, attribute_count, 0, 0, 0)
    element += struct.pack("<IIIHBBI", 0xFFFFFFFF, 1, 2, 8, 0, 0x03, 2)
    element += struct.pack("<IIIHBBI", 0xFFFFFFFF, 3, 4, 8, 0, 0x03, 4)

    document_size = 8 + len(pool) + len(element)
    return struct.pack("<HHI", 0x0003, 8, document_size) + pool + element


class BinaryManifestTests(unittest.TestCase):
    def test_parse_manifest_attributes(self):
        parsed = parse_binary_manifest(_make_manifest())
        self.assertEqual(parsed[0][0], "manifest")
        self.assertEqual(parsed[0][1]["package"], "com.example.chatplus")
        self.assertEqual(parsed[0][1]["split"], "config.test")

    def test_rejects_non_binary_xml(self):
        with self.assertRaises(AuditError):
            parse_binary_manifest(b"<manifest />")

    def test_rejects_truncated_document(self):
        with self.assertRaises(AuditError):
            parse_binary_manifest(struct.pack("<HHI", 0x0003, 8, 100))

    def test_length_decoders(self):
        self.assertEqual(_decode_length8(bytes([0x05]), 0), (5, 1))
        self.assertEqual(_decode_length8(bytes([0x81, 0x02]), 0), (258, 2))
        self.assertEqual(_decode_length16(struct.pack("<H", 12), 0), (12, 2))
        self.assertEqual(_decode_length16(struct.pack("<HH", 0x8002, 7), 0), (131079, 4))


class NativeLibraryTests(unittest.TestCase):
    def test_elf_abi_mismatch_is_rejected(self):
        elf = bytearray(20)
        elf[:4], elf[4], elf[5] = b"\x7fELF", 1, 1
        struct.pack_into("<H", elf, 18, 40)
        with self.assertRaises(AuditError):
            _parse_elf(bytes(elf), "x86", "lib/x86/test.so")

    def test_elf_x86_header_is_accepted(self):
        elf = bytearray(20)
        elf[:4], elf[4], elf[5] = b"\x7fELF", 1, 1
        struct.pack_into("<H", elf, 18, 3)
        parsed = _parse_elf(bytes(elf), "x86", "lib/x86/test.so")
        self.assertEqual(parsed["elf_class"], 32)
        self.assertEqual(parsed["machine"], 3)


class ApkContainerTests(unittest.TestCase):
    def test_audit_reports_manifest_and_crc_status(self):
        with TemporaryDirectory() as temp_dir:
            apk_path = Path(temp_dir) / "split_config.test.apk"
            with zipfile.ZipFile(apk_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("AndroidManifest.xml", _make_manifest())
                archive.writestr("resources.arsc", b"resource-table")
                archive.writestr("stamp-cert-sha256", bytes(range(32)))
            result = audit_apk(apk_path)
            self.assertEqual(result.package, "com.example.chatplus")
            self.assertEqual(result.split, "config.test")
            self.assertEqual(result.zip_integrity, "ok")
            self.assertEqual(result.status, "WARN")

    def test_unsafe_zip_path_is_flagged(self):
        with TemporaryDirectory() as temp_dir:
            apk_path = Path(temp_dir) / "unsafe.apk"
            with zipfile.ZipFile(apk_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("../escape.txt", b"bad")
                archive.writestr("AndroidManifest.xml", _make_manifest())
                archive.writestr("stamp-cert-sha256", bytes(range(32)))
            result = audit_apk(apk_path)
            self.assertIn("unsafe_zip_path", {finding.code for finding in result.findings})
            self.assertEqual(result.status, "ERROR")


if __name__ == "__main__":
    unittest.main()
