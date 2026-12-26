import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tools.vendor_icon_audit import IconAuditError, audit_icon_resources, _validate_vector

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"


class VendorIconResourceTests(unittest.TestCase):
    def test_all_six_vector_ports_validate(self):
        report = audit_icon_resources(ROOT)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["supplied_and_validated"], 6)
        self.assertEqual(report["catalog_widget_icon_count"], 13)
        self.assertEqual(report["not_supplied_in_this_batch"], 7)

    def test_manifest_declares_exactly_six_supplied_icons(self):
        manifest = json.loads(INDEX.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["icons"]), 6)
        self.assertEqual(manifest["source_split"], "config.xxxhdpi")

    def test_wrong_fill_type_is_rejected(self):
        metadata = json.loads(INDEX.read_text())["icons"]["widgets_icon_tick"]
        path = ROOT / metadata["vector_path"]
        data = path.read_bytes().replace(b'evenOdd', b'nonZero')
        with self.assertRaises(IconAuditError):
            _validate_vector(data, metadata, "tick")

    def test_wrong_viewport_is_rejected(self):
        metadata = json.loads(INDEX.read_text())["icons"]["widgets_icon_tick"]
        path = ROOT / metadata["vector_path"]
        data = path.read_bytes().replace(b'viewportWidth="96"', b'viewportWidth="95"')
        with self.assertRaises(IconAuditError):
            _validate_vector(data, metadata, "tick")

    def test_malformed_xml_is_rejected(self):
        metadata = json.loads(INDEX.read_text())["icons"]["widgets_icon_tick"]
        with self.assertRaises(IconAuditError):
            _validate_vector(b"<vector", metadata, "tick")

    def test_missing_resource_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "repo"
            shutil.copytree(ROOT, copy)
            metadata = json.loads((copy / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json").read_text())
            (copy / metadata["icons"]["widgets_icon_tick"]["vector_path"]).unlink()
            with self.assertRaises(IconAuditError):
                audit_icon_resources(copy)

    def test_symlink_resource_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "repo"
            shutil.copytree(ROOT, copy)
            metadata = json.loads((copy / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json").read_text())
            target = copy / metadata["icons"]["widgets_icon_tick"]["vector_path"]
            real = target.with_suffix(".real")
            shutil.copyfile(target, real)
            target.unlink()
            target.symlink_to(real.name)
            with self.assertRaises(IconAuditError):
                audit_icon_resources(copy)

    def test_altered_source_identity_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "repo"
            shutil.copytree(ROOT, copy)
            path = copy / "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"
            manifest = json.loads(path.read_text())
            manifest["source_split"] = "config.hdpi"
            path.write_text(json.dumps(manifest))
            with self.assertRaises(IconAuditError):
                audit_icon_resources(copy)


if __name__ == "__main__":
    unittest.main()
