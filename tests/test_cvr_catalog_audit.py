import base64
import tempfile
import unittest
import zipfile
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
            ("__________________________", "Haptics available: %1$s"),
            ("____________________", "Hello world"),
        ))
        self.assertEqual(result["entry_count"], 2)
        self.assertEqual(result["entries"][0]["key"], "__________________________")
        self.assertEqual(result["entries"][0]["value"], "Haptics available: %1$s")
        self.assertEqual(result["entries"][0]["placeholders"], ["%1$s"])

    def test_preserves_repeated_opaque_keys_without_dropping_entries(self):
        result = parse_catalog(catalog(("same", "first"), ("same", "second")))
        self.assertEqual(result["entry_count"], 2)
        self.assertEqual(result["duplicate_key_count"], 1)
        self.assertEqual(result["duplicate_keys"], {"same": 2})
        self.assertEqual([entry["value"] for entry in result["entries"]], ["first", "second"])

    def test_rejects_wrong_version(self):
        with self.assertRaises(CatalogError):
            parse_catalog(b"version:1\nstring|key|SGk=\n")

    def test_rejects_invalid_base64(self):
        with self.assertRaises(CatalogError):
            parse_catalog(b"version:0\nstring|key|%%%\n")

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

    def test_rejects_oversized_catalog(self):
        with self.assertRaises(CatalogError):
            parse_catalog(b"x" * (MAX_FILE_BYTES + 1))

    def test_directory_scan_compares_locales_without_cross_locale_conflicts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "module" / "values").mkdir(parents=True)
            (root / "module" / "values-pl").mkdir()
            (root / "module" / "values-ar").mkdir()
            (root / "module" / "values" / "strings.cvr").write_bytes(catalog(("id", "Hello %1$s")))
            (root / "module" / "values-pl" / "strings.cvr").write_bytes(catalog(("id", "Cześć %1$s")))
            (root / "module" / "values-ar" / "strings.cvr").write_bytes(catalog(("id", "%1$s مرحبا")))
            report = audit_paths([root])
            self.assertEqual(report["catalog_count"], 3)
            self.assertEqual(report["warning_count"], 0)
            self.assertEqual(report["status"], "PASS")

    def test_placeholder_order_can_change_without_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "module" / "values").mkdir(parents=True)
            (root / "module" / "values-pl").mkdir()
            (root / "module" / "values" / "strings.cvr").write_bytes(catalog(("id", "%1$s %2$d")))
            (root / "module" / "values-pl" / "strings.cvr").write_bytes(catalog(("id", "%2$d %1$s")))
            report = audit_paths([root])
            self.assertEqual(report["warning_count"], 0)

    def test_placeholder_mismatch_is_reported_as_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "module" / "values").mkdir(parents=True)
            (root / "module" / "values-pl").mkdir()
            (root / "module" / "values" / "strings.cvr").write_bytes(catalog(("id", "%1$s")))
            (root / "module" / "values-pl" / "strings.cvr").write_bytes(catalog(("id", "%2$s")))
            report = audit_paths([root])
            self.assertEqual(report["warning_count"], 1)
            self.assertEqual(report["warnings"][0]["kind"], "placeholder_multiset_mismatch")
            self.assertEqual(report["status"], "WARN")

    def test_entry_count_mismatch_is_reported_as_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "module" / "values").mkdir(parents=True)
            (root / "module" / "values-pt-rBR").mkdir()
            (root / "module" / "values" / "strings.cvr").write_bytes(catalog(("one", "One"), ("two", "Two")))
            (root / "module" / "values-pt-rBR" / "strings.cvr").write_bytes(catalog(("one", "Um")))
            report = audit_paths([root])
            self.assertEqual(report["warnings"][0]["kind"], "entry_count_mismatch")
            self.assertEqual(report["status"], "WARN")

    def test_zip_archive_scan_preserves_catalogs_and_locales(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "base.zip"
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as output:
                output.writestr("base/assets/module/values/strings.cvr", catalog(("id", "Hello")))
                output.writestr("base/assets/module/values-pl/strings.cvr", catalog(("id", "Cześć")))
                output.writestr("base/classes.dex", b"not inspected as CVR")
            report = audit_paths([archive])
            self.assertEqual(report["catalog_count"], 2)
            self.assertEqual(report["module_count"], 1)
            self.assertEqual(report["warning_count"], 0)

    def test_zip_archive_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "unsafe.zip"
            with zipfile.ZipFile(archive, "w") as output:
                output.writestr("../outside/values/strings.cvr", catalog(("id", "value")))
            with self.assertRaises(CatalogError):
                audit_paths([archive])

    def test_zip_archive_rejects_duplicate_catalog_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "duplicate.zip"
            with zipfile.ZipFile(archive, "w") as output:
                output.writestr("module/values/strings.cvr", catalog(("id", "one")))
                output.writestr("module/values/strings.cvr", catalog(("id", "two")))
            with self.assertRaises(CatalogError):
                audit_paths([archive])

    def test_directory_scan_rejects_symlink_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.cvr"
            target.write_bytes(catalog(("key", "value")))
            locale = root / "values-pl"
            locale.mkdir()
            try:
                (locale / "strings.cvr").symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks are unavailable on this platform")
            with self.assertRaises(CatalogError):
                audit_paths([root])

    def test_directory_scan_rejects_empty_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(CatalogError):
                audit_paths([Path(directory)])


if __name__ == "__main__":
    unittest.main()
