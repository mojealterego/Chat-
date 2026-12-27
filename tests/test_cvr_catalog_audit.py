import base64
import tempfile
import unittest
from pathlib import Path

from tools.cvr_catalog_audit import (
    MAX_FILE_BYTES,
    CatalogError,
    audit_paths,
    parse_catalog,
)


def catalog(*pairs):
    rows = ["version:0"]
    for key, value in pairs:
        rows.append("string|" + key + "|" + base64.b64encode(value.encode()).decode())
    return ("\n".join(rows) + "\n").encode()


class CvrCatalogTests(unittest.TestCase):
    def test_decodes_values_and_preserves_opaque_keys(self):
        result = parse_catalog(catalog(
            ("______________________________", "Haptics available: %1$s"),
            ("____________________", "Hello world"),
        ))
        self.assertEqual(result["entry_count"], 2)
        self.assertEqual(result["entries"][0]["key"], "______________________________")
        self.assertEqual(result["entries"][0]["value"], "Haptics available: %1$s")
        self.assertEqual(result["entries"][0]["placeholders"], ["%1$s"])

    def test_rejects_wrong_version(self):
        with self.assertRaises(CatalogError):
            parse_catalog(b"version:1\nstring|key|SGk=\n")

    def test_rejects_invalid_base64(self):
        with self.assertRaises(CatalogError):
            parse_catalog(b"version:0\nstring|key|%%%\n")

    def test_rejects_duplicate_keys(self):
        with self.assertRaises(CatalogError):
            parse_catalog(catalog(("same", "one"), ("same", "two")))

    def test_rejects_invalid_utf8_value(self):
        with self.assertRaises(CatalogError):
            parse_catalog(b"version:0\nstring|key|/w==\n")

    def test_rejects_invalid_key_and_extra_delimiters(self):
        with self.assertRaises(CatalogError):
            parse_catalog(catalog(("bad|key", "value")))
        with self.assertRaises(CatalogError):
            parse_catalog(b"version:0\nstring|key|SGk=|extra\n")

    def test_rejects_empty_catalog(self):
        with self.assertRaises(CatalogError):
            parse_catalog(b"version:0\n")

    def test_rejects_nul_value(self):
        with self.assertRaises(CatalogError):
            parse_catalog(b"version:0\nstring|key|AA==\n")

    def test_audit_reports_conflicting_definitions(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.cvr"
            second = Path(directory) / "second.cvr"
            first.write_bytes(catalog(("shared", "one")))
            second.write_bytes(catalog(("shared", "two")))
            report = audit_paths([first, second])
            self.assertEqual(report["conflict_count"], 1)
            self.assertEqual(report["status"], "ERROR")

    def test_audit_accepts_identical_definitions(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.cvr"
            second = Path(directory) / "second.cvr"
            first.write_bytes(catalog(("shared", "same")))
            second.write_bytes(catalog(("shared", "same")))
            report = audit_paths([first, second])
            self.assertEqual(report["conflict_count"], 0)
            self.assertEqual(report["status"], "PASS")

    def test_audit_rejects_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "target.cvr"
            link = Path(directory) / "link.cvr"
            target.write_bytes(catalog(("key", "value")))
            try:
                link.symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks are unavailable on this platform")
            with self.assertRaises((CatalogError, OSError)):
                audit_paths([link])

    def test_audit_rejects_oversized_file_before_full_read(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "large.cvr"
            with source.open("wb") as stream:
                stream.truncate(MAX_FILE_BYTES + 1)
            with self.assertRaises(CatalogError):
                audit_paths([source])

    def test_directory_scan_finds_nested_locale_catalogs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "values").mkdir()
            (root / "values-pl").mkdir()
            (root / "values-ar" / "nested").mkdir(parents=True)
            (root / "values" / "strings.commonMain.cvr").write_bytes(catalog(("base", "Hello")))
            (root / "values-pl" / "strings.commonMain.cvr").write_bytes(catalog(("base", "Cześć")))
            (root / "values-ar" / "nested" / "strings.commonMain.cvr").write_bytes(catalog(("base", "مرحبا")))
            report = audit_paths([root])
            self.assertEqual(report["catalog_count"], 3)
            self.assertEqual(report["conflict_count"], 0)
            self.assertEqual(report["status"], "PASS")
            self.assertEqual({item["locale"] for item in report["catalogs"]}, {"default", "pl", "ar"})

    def test_directory_scan_rejects_symlink_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.cvr"
            target.write_bytes(catalog(("key", "value")))
            locale = root / "values-pl"
            locale.mkdir()
            try:
                (locale / "strings.commonMain.cvr").symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks are unavailable on this platform")
            with self.assertRaises(CatalogError):
                audit_paths([root])

    def test_directory_scan_rejects_empty_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(CatalogError):
                audit_paths([Path(directory)])

    def test_directory_scan_ignores_non_cvr_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.txt").write_text("not a catalog", encoding="utf-8")
            (root / "values").mkdir()
            (root / "values" / "strings.cvr").write_bytes(catalog(("key", "value")))
            report = audit_paths([root])
            self.assertEqual(report["catalog_count"], 1)


if __name__ == "__main__":
    unittest.main()
