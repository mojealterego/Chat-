import struct
import unittest
from unittest.mock import patch
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.apkm_audit import (
    AuditError,
    _decode_length8,
    _decode_length16,
    _parse_elf,
    _manifest_summary,
    audit_apk,
    audit_batch,
    parse_binary_manifest,
)


def _short_len8(value: int) -> bytes:
    if value >= 0x80:
        raise ValueError("test helper supports one-byte lengths only")
    return bytes([value])


def _make_manifest(split: str | None = "config.test") -> bytes:
    strings = ["manifest", "package", "com.example.chatplus", "split", "config.test", "versionCode", "application"]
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
    attribute_count = 3 if split is not None else 2
    element_size = 16 + attribute_start + attribute_size * attribute_count
    element = bytearray(struct.pack("<HHIII", 0x0102, 16, element_size, 1, 0xFFFFFFFF))
    element += struct.pack("<IIHHHHHH", 0xFFFFFFFF, 0, attribute_start,
                           attribute_size, attribute_count, 0, 0, 0)
    element += struct.pack("<IIIHBBI", 0xFFFFFFFF, 1, 2, 8, 0, 0x03, 2)
    if split is not None:
        element += struct.pack("<IIIHBBI", 0xFFFFFFFF, 3, 4, 8, 0, 0x03, 4)
    element += struct.pack("<IIIHBBI", 0xFFFFFFFF, 5, 0xFFFFFFFF, 8, 0, 0x10, 2632129)

    application_size = 16 + 20
    application = bytearray(struct.pack(
        "<HHIII", 0x0102, 16, application_size, 1, 0xFFFFFFFF
    ))
    application += struct.pack(
        "<IIHHHHHH", 0xFFFFFFFF, 6, 20, 20, 0, 0, 0, 0
    )

    document_size = 8 + len(pool) + len(element) + len(application)
    return struct.pack("<HHI", 0x0003, 8, document_size) + pool + element + application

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



    def test_rejects_declared_document_size_with_trailing_bytes(self):
        manifest = _make_manifest() + b"x"
        with self.assertRaises(AuditError):
            parse_binary_manifest(manifest)

    def test_rejects_duplicate_attribute_names(self):
        manifest = bytearray(_make_manifest())
        string_pool_size = struct.unpack_from("<I", manifest, 12)[0]
        element_offset = 8 + string_pool_size
        attribute_base = element_offset + 16 + 20
        first_name = struct.unpack_from("<I", manifest, attribute_base + 4)[0]
        struct.pack_into("<I", manifest, attribute_base + 20 + 4, first_name)
        with self.assertRaises(AuditError):
            parse_binary_manifest(bytes(manifest))

    def test_rejects_nonterminated_utf8_string_pool_item(self):
        manifest = bytearray(_make_manifest())
        string_count = struct.unpack_from("<I", manifest, 16)[0]
        strings_start = struct.unpack_from("<I", manifest, 28)[0]
        last_relative = struct.unpack_from("<I", manifest, 36 + (string_count - 1) * 4)[0]
        position = 8 + strings_start + last_relative
        first_length = manifest[position]
        second_length = manifest[position + 1]
        terminator = position + 2 + second_length
        self.assertEqual(first_length, second_length)
        manifest[terminator] = 0x7F
        with self.assertRaises(AuditError):
            parse_binary_manifest(bytes(manifest))

    def test_rejects_non_unique_manifest_root(self):
        manifest = bytearray(_make_manifest())
        duplicate = manifest + manifest[8:]
        struct.pack_into("<I", duplicate, 4, len(duplicate))
        with self.assertRaises(AuditError):
            _manifest_summary(bytes(duplicate))


def _make_elf(elf_class: int, machine: int, *, stack_flags: int = 6,
              include_relro: bool = True, bind_now: bool = True,
              writable_executable: bool = False, dynamic_null: bool = True) -> bytes:
    is_64 = elf_class == 2
    header_size = 64 if is_64 else 52
    phentsize = 56 if is_64 else 32
    phoff = header_size
    data = bytearray(0x400 if is_64 else 0x300)
    data[:7] = b"\x7fELF" + bytes([elf_class, 1, 1])
    phdrs = []

    strtab = b"\x00libc.so\x00libtest.so\x00"
    dynamic_values = [(5, 0x240 if is_64 else 0x200),
                      (10, len(strtab)), (1, 1), (14, 9)]
    if bind_now:
        dynamic_values.append((24, 0))
    if dynamic_null:
        dynamic_values.append((0, 0))
    entry_size = 16 if is_64 else 8
    dynamic_bytes = bytearray()
    for tag, value in dynamic_values:
        dynamic_bytes += struct.pack("<qQ" if is_64 else "<iI", tag, value)
    dynamic_offset = 0x160  # Beyond the full ELF64 program-header table (0x120).
    strtab_offset = 0x240 if is_64 else 0x200
    data[dynamic_offset:dynamic_offset + len(dynamic_bytes)] = dynamic_bytes
    data[strtab_offset:strtab_offset + len(strtab)] = strtab

    load_flags = 5 | (2 if writable_executable else 0)
    phdrs.append((1, 0, 0, len(data), len(data), load_flags, 0x1000))
    phdrs.append((2, dynamic_offset, dynamic_offset, len(dynamic_bytes), len(dynamic_bytes), 6, 8 if is_64 else 4))
    phdrs.append((0x6474E551, 0, 0, 0, 0, stack_flags, 16))
    if include_relro:
        phdrs.append((0x6474E552, 0x180, 0x180, 0x20, 0x20, 4, 1))
    phnum = len(phdrs)

    if is_64:
        struct.pack_into("<HHIQQQIHHHHHH", data, 16, 3, machine, 1, 0, phoff, 0, 0,
                         header_size, phentsize, phnum, 0, 0, 0)
        for index, (ptype, offset, vaddr, filesz, memsz, flags, align) in enumerate(phdrs):
            struct.pack_into("<IIQQQQQQ", data, phoff + index * phentsize,
                             ptype, flags, offset, vaddr, vaddr, filesz, memsz, align)
    else:
        struct.pack_into("<HHIIIIIHHHHHH", data, 16, 3, machine, 1, 0, phoff, 0, 0,
                         header_size, phentsize, phnum, 0, 0, 0)
        for index, (ptype, offset, vaddr, filesz, memsz, flags, align) in enumerate(phdrs):
            struct.pack_into("<IIIIIIII", data, phoff + index * phentsize,
                             ptype, offset, vaddr, vaddr, filesz, memsz, flags, align)
    return bytes(data)


class NativeLibraryTests(unittest.TestCase):
    def test_elf_abi_mismatch_is_rejected(self):
        with self.assertRaises(AuditError):
            _parse_elf(_make_elf(1, 40), "x86", "lib/x86/test.so")

    def test_elf_x86_header_and_hardening_are_parsed(self):
        parsed = _parse_elf(_make_elf(1, 3), "x86", "lib/x86/test.so")
        self.assertEqual(parsed["elf_class"], 32)
        self.assertEqual(parsed["machine"], 3)
        self.assertEqual(parsed["soname"], "libtest.so")
        self.assertEqual(parsed["needed"], ["libc.so"])
        self.assertTrue(parsed["gnu_relro"])
        self.assertTrue(parsed["non_executable_stack"])
        self.assertTrue(parsed["bind_now"])
        self.assertFalse(parsed["writable_executable_load_segment"])

    def test_elf64_x86_64_is_parsed(self):
        parsed = _parse_elf(_make_elf(2, 62), "x86_64", "lib/x86_64/test.so")
        self.assertEqual(parsed["elf_class"], 64)
        self.assertEqual(parsed["machine"], 62)
        self.assertTrue(parsed["bind_now"])

    def test_elf_arm64_is_parsed(self):
        parsed = _parse_elf(_make_elf(2, 183), "arm64-v8a", "lib/arm64-v8a/test.so")
        self.assertEqual(parsed["machine"], 183)

    def test_elf_armv7_is_parsed(self):
        parsed = _parse_elf(_make_elf(1, 40), "armeabi-v7a", "lib/armeabi-v7a/test.so")
        self.assertEqual(parsed["machine"], 40)

    def test_rejects_non_shared_elf_type(self):
        malformed = bytearray(_make_elf(1, 3))
        struct.pack_into("<H", malformed, 16, 2)
        with self.assertRaises(AuditError):
            _parse_elf(bytes(malformed), "x86", "lib/x86/test.so")

    def test_rejects_out_of_bounds_program_header_table(self):
        malformed = bytearray(_make_elf(1, 3))
        struct.pack_into("<I", malformed, 28, len(malformed) - 4)
        with self.assertRaises(AuditError):
            _parse_elf(bytes(malformed), "x86", "lib/x86/test.so")

    def test_rejects_program_segment_outside_file(self):
        malformed = bytearray(_make_elf(1, 3))
        # PT_LOAD p_filesz is the fifth uint32 in the ELF32 program header.
        phoff = struct.unpack_from("<I", malformed, 28)[0]
        struct.pack_into("<I", malformed, phoff + 16, len(malformed) + 1)
        with self.assertRaises(AuditError):
            _parse_elf(bytes(malformed), "x86", "lib/x86/test.so")

    def test_rejects_missing_dynamic_terminator(self):
        with self.assertRaises(AuditError):
            _parse_elf(_make_elf(1, 3, dynamic_null=False), "x86", "lib/x86/test.so")

    def test_reports_missing_linker_hardening(self):
        parsed = _parse_elf(
            _make_elf(1, 3, stack_flags=7, include_relro=False, bind_now=False),
            "x86", "lib/x86/test.so",
        )
        self.assertFalse(parsed["non_executable_stack"])
        self.assertFalse(parsed["gnu_relro"])
        self.assertFalse(parsed["bind_now"])

    def test_detects_writable_executable_load_segment(self):
        parsed = _parse_elf(
            _make_elf(1, 3, writable_executable=True), "x86", "lib/x86/test.so"
        )
        self.assertTrue(parsed["writable_executable_load_segment"])


class ApkContainerTests(unittest.TestCase):


    def test_apk_audit_rejects_writable_executable_native_segment(self):
        with TemporaryDirectory() as temp_dir:
            apk_path = Path(temp_dir) / "split_config.x86.apk"
            with zipfile.ZipFile(apk_path, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr("AndroidManifest.xml", _make_manifest())
                archive.writestr("resources.arsc", b"resource-table")
                archive.writestr("stamp-cert-sha256", bytes(range(32)))
                archive.writestr("lib/x86/libunsafe.so", _make_elf(
                    1, 3, writable_executable=True
                ))
            result = audit_apk(apk_path)
        self.assertIn("elf_writable_executable_segment",
                      {finding.code for finding in result.findings})
        self.assertEqual(result.status, "ERROR")
        self.assertTrue(result.native_libraries[0]["writable_executable_load_segment"])

    def test_apk_audit_reports_missing_elf_hardening_as_warning(self):
        with TemporaryDirectory() as temp_dir:
            apk_path = Path(temp_dir) / "split_config.x86.apk"
            with zipfile.ZipFile(apk_path, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr("AndroidManifest.xml", _make_manifest())
                archive.writestr("resources.arsc", b"resource-table")
                archive.writestr("stamp-cert-sha256", bytes(range(32)))
                archive.writestr("lib/x86/libweak.so", _make_elf(
                    1, 3, include_relro=False, bind_now=False, stack_flags=7
                ))
            result = audit_apk(apk_path)
        codes = {finding.code for finding in result.findings}
        self.assertIn("elf_gnu_relro_missing", codes)
        self.assertIn("elf_bind_now_missing", codes)
        self.assertIn("elf_executable_or_missing_stack_guard", codes)
        self.assertEqual(result.status, "WARN")


    def test_base_apk_without_split_attribute_is_accepted(self):
        with TemporaryDirectory() as temp_dir:
            apk_path = Path(temp_dir) / "base.apk"
            with zipfile.ZipFile(apk_path, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr("AndroidManifest.xml", _make_manifest(split=None))
                archive.writestr("resources.arsc", b"resource-table")
                archive.writestr("stamp-cert-sha256", bytes(range(32)))
            result = audit_apk(apk_path)
            self.assertEqual(result.status, "WARN")
            self.assertEqual(result.package, "com.example.chatplus")
            self.assertEqual(result.split, "base")
            self.assertIsNotNone(result.version_code)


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



    def _valid_apk(self, path: Path, *, split: str = "config.test") -> None:
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("AndroidManifest.xml", _make_manifest())
            archive.writestr("resources.arsc", b"resource-table")
            archive.writestr("stamp-cert-sha256", bytes(range(32)))

    def test_rejects_symlink_source_apk(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            target = root / "target.apk"
            self._valid_apk(target)
            link = root / "split_config.test.apk"
            link.symlink_to(target)
            result = audit_apk(link)
            self.assertEqual(result.status, "ERROR")
            self.assertIn("apk_open_failed", {finding.code for finding in result.findings})

    def test_rejects_symlink_parent_directory(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            actual = root / "actual"
            actual.mkdir()
            apk = actual / "split_config.test.apk"
            self._valid_apk(apk)
            link = root / "linked"
            link.symlink_to(actual, target_is_directory=True)
            result = audit_apk(link / apk.name)
            self.assertEqual(result.status, "ERROR")
            self.assertIn("apk_open_failed", {finding.code for finding in result.findings})

    def test_rejects_symlink_member_inside_zip(self):
        import stat
        with TemporaryDirectory() as temp_dir:
            apk = Path(temp_dir) / "split_config.test.apk"
            with zipfile.ZipFile(apk, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr("AndroidManifest.xml", _make_manifest())
                link = zipfile.ZipInfo("lib/x86/libbad.so")
                link.create_system = 3
                link.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(link, "../outside")
            result = audit_apk(apk)
            self.assertIn("zip_symlink_entry", {finding.code for finding in result.findings})
            self.assertEqual(result.status, "ERROR")


    def test_preflight_skips_manifest_and_elf_parsing_over_expansion_budget(self):
        with TemporaryDirectory() as temp_dir:
            apk_path = Path(temp_dir) / "split_config.test.apk"
            with zipfile.ZipFile(apk_path, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr("AndroidManifest.xml", _make_manifest())
                archive.writestr("resources.arsc", b"resource-table-payload")
                archive.writestr("stamp-cert-sha256", bytes(range(32)))
            with patch("tools.apkm_audit.MAX_TOTAL_UNCOMPRESSED", 1):
                result = audit_apk(apk_path)
            codes = {finding.code for finding in result.findings}
            self.assertEqual(result.status, "ERROR")
            self.assertIn("archive_too_large", codes)
            self.assertIn("manifest_parse_skipped_expansion_limit", codes)
            self.assertEqual(result.zip_integrity, "not_checked_expansion_limit")
            self.assertIsNone(result.package)

    def test_rejects_batch_above_configured_limit(self):
        from tools.apkm_audit import MAX_BATCH_APKS
        report = audit_batch([Path(f"missing-{index}.apk") for index in range(MAX_BATCH_APKS + 1)])
        self.assertEqual(report["summary"]["batch_status"], "INCOMPLETE")
        self.assertEqual(report["group_findings"][0]["code"], "apk_batch_limit")
        self.assertEqual(report["files"], [])


    def test_empty_batch_is_incomplete_not_pass(self):
        report = audit_batch([])
        self.assertEqual(report["summary"]["batch_status"], "INCOMPLETE")
        self.assertEqual(report["group_findings"][0]["code"], "empty_apk_batch")

    def test_duplicate_manifest_split_identity_is_rejected(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            first, second = root / "first.apk", root / "second.apk"
            self._valid_apk(first)
            self._valid_apk(second)
            report = audit_batch([first, second])
            self.assertEqual(report["summary"]["batch_status"], "INCOMPLETE")
            self.assertIn("duplicate_split_identity",
                          {finding["code"] for finding in report["group_findings"]})

if __name__ == "__main__":
    unittest.main()
