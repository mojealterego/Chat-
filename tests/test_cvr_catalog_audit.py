import base64
import unittest

from tools.cvr_catalog_audit import CatalogError, parse_catalog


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


if __name__ == "__main__":
    unittest.main()
