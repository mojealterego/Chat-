import tempfile
import unittest
from pathlib import Path

from tools.validate_android_strings import validate_resource_root


def _write_bundle(root: Path, folder: str, app_name="Chat+", extra="", omit=()):
    directory = root / folder
    directory.mkdir(parents=True, exist_ok=True)
    values = {
        "app_name": f'<string name="app_name" translatable="false">{app_name}</string>',
        "brand_tagline": '<string name="brand_tagline">One space</string>',
        "welcome_title": '<string name="welcome_title">Welcome</string>',
        "welcome_body": '<string name="welcome_body">Welcome body</string>',
        "composer_hint": '<string name="composer_hint">Message</string>',
        "send": '<string name="send">Send</string>',
    }
    body = "".join(value for key, value in values.items() if key not in set(omit))
    (directory / "strings.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n' + '<resources>' + body + extra + '</resources>',
        encoding="utf-8",
    )


class AndroidStringValidationTests(unittest.TestCase):
    def test_complete_locales_pass_key_parity_and_brand(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_bundle(root, "values")
            _write_bundle(root, "values-pl")
            report = validate_resource_root(root)
            self.assertEqual(report["status"], "PASS")
            self.assertEqual(report["bundle_count"], 2)

    def test_missing_localized_key_fails(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_bundle(root, "values")
            _write_bundle(root, "values-pl", omit=("send",))
            report = validate_resource_root(root)
            self.assertEqual(report["status"], "ERROR")
            self.assertTrue(any("missing resource keys" in error for error in report["errors"]))

    def test_extra_localized_key_fails(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_bundle(root, "values")
            _write_bundle(root, "values-pl", extra='<string name="other">Extra</string>')
            report = validate_resource_root(root)
            self.assertEqual(report["status"], "ERROR")
            self.assertTrue(any("unexpected resource keys" in error for error in report["errors"]))

    def test_mismatched_brand_name_fails(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_bundle(root, "values", app_name="ChatGPT")
            report = validate_resource_root(root)
            self.assertEqual(report["status"], "ERROR")
            self.assertTrue(any("application label" in error for error in report["errors"]))

    def test_duplicate_keys_fail(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_bundle(root, "values", extra='<string name="send">Again</string>')
            report = validate_resource_root(root)
            self.assertEqual(report["status"], "ERROR")
            self.assertTrue(any("duplicate string" in error for error in report["errors"]))

    def test_placeholder_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_bundle(root, "values")
            _write_bundle(root, "values-pl", extra='<string name="count">Wynik %d</string>')
            default_path = root / "values" / "strings.xml"
            source = default_path.read_text(encoding="utf-8").replace(
                '</resources>', '<string name="count">Result %d</string></resources>'
            )
            default_path.write_text(source, encoding="utf-8")
            pl_path = root / "values-pl" / "strings.xml"
            source = pl_path.read_text(encoding="utf-8").replace("%d", "%s")
            pl_path.write_text(source, encoding="utf-8")
            report = validate_resource_root(root)
            self.assertEqual(report["status"], "ERROR")
            self.assertTrue(any("placeholder mismatch" in error for error in report["errors"]))

    def test_missing_default_bundle_fails(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            report = validate_resource_root(Path(temp_dir))
            self.assertEqual(report["status"], "ERROR")
            self.assertEqual(report["bundle_count"], 0)


if __name__ == "__main__":
    unittest.main()
