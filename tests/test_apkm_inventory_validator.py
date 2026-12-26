import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.apkm_inventory_validator import InventoryError, validate_inventory


def fixture_documents():
    splits = [
        {"filename": "split_config.pl.apk", "split": "config.pl", "size_bytes": 100,
         "classification": "locale", "batch": "initial-batch-001"},
        {"filename": "split_config.hdpi.apk", "split": "config.hdpi", "size_bytes": 200,
         "classification": "density", "batch": "initial-batch-001"},
        {"filename": "split_config.arm64_v8a.apk", "split": "config.arm64_v8a", "size_bytes": 300,
         "classification": "abi", "batch": "initial-batch-001"},
    ]
    sidecar_names = [
        "split_config.pl-stamp-cert-sha256",
        "split_config.hdpi-stamp-cert-sha256",
        "split_config.arm64_v8a-stamp-cert-sha256",
    ]
    return {
        "apkm/all-splits-index.json": {
            "splits": splits, "total_split_size_bytes": 600,
            "package": "org.example.app", "version_code": 7, "min_sdk": 26,
            "base_apk_received": True, "release_set_status": "COMPLETE",
            "coverage": {"density_qualifiers": ["hdpi"]},
        },
        "apkm/source-metadata-2632129.json": {
            "package": "org.example.app", "version_code": 7, "min_api": 26,
            "expected_languages": ["pl"], "expected_abis": ["arm64-v8a"],
        },
        "apkm/package-audit-2632129.json": {
            "release": {"package": "org.example.app", "version_code": 7, "min_api": 26},
            "summary": {"split_apks_received": 3, "split_apk_bytes": 600,
                        "missing_payloads": [], "release_status": "COMPLETE"},
        },
        "apkm/stamp-sidecars/index.json": {
            "files": sidecar_names, "sidecar_count": 3,
            "split_dimensions": {
                "language_splits": ["pl"], "density_splits": ["hdpi"],
                "abi_splits": ["arm64_v8a"],
            },
        },
        "apkm/initial-batch-001.json": {
            "batch": "initial-batch-001",
            "files": [
                {"filename": item["filename"], "split": item["split"],
                 "size_bytes": item["size_bytes"]}
                for item in splits
            ],
        },
        "apkm/initial-batch-002.json": {"batch": "initial-batch-002", "files": []},
        "apkm/initial-batch-003.json": {"batch": "initial-batch-003", "files": []},
    }


class ApkInventoryValidatorTests(unittest.TestCase):
    def run_fixture(self, documents):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        def read_json(_root, relative):
            if relative not in documents:
                raise InventoryError(f"fixture missing {relative}")
            return documents[relative]
        with patch("tools.apkm_inventory_validator._read_json", side_effect=read_json):
            return validate_inventory(root)

    def test_complete_cross_inventory_passes(self):
        report = self.run_fixture(fixture_documents())
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["split_count"], 3)
        self.assertEqual(report["split_bytes"], 600)
        self.assertEqual(report["class_counts"], {"locale": 1, "density": 1, "abi": 1})
        self.assertEqual(report["sidecar_count"], 3)

    def test_batch_missing_split_is_rejected(self):
        documents = fixture_documents()
        documents["apkm/initial-batch-001.json"]["files"].pop()
        with self.assertRaises(InventoryError):
            self.run_fixture(documents)

    def test_batch_size_mismatch_is_rejected(self):
        documents = fixture_documents()
        documents["apkm/initial-batch-001.json"]["files"][0]["size_bytes"] = 101
        with self.assertRaises(InventoryError):
            self.run_fixture(documents)

    def test_duplicate_batch_membership_is_rejected(self):
        documents = fixture_documents()
        documents["apkm/initial-batch-002.json"]["files"].append(
            documents["apkm/initial-batch-001.json"]["files"][0]
        )
        with self.assertRaises(InventoryError):
            self.run_fixture(documents)

    def test_duplicate_split_names_are_rejected(self):
        documents = fixture_documents()
        documents["apkm/all-splits-index.json"]["splits"][1]["filename"] = "split_config.pl.apk"
        with self.assertRaises(InventoryError):
            self.run_fixture(documents)

    def test_master_split_byte_total_is_rejected_on_mismatch(self):
        documents = fixture_documents()
        documents["apkm/all-splits-index.json"]["total_split_size_bytes"] = 599
        with self.assertRaises(InventoryError):
            self.run_fixture(documents)

    def test_locale_coverage_mismatch_is_rejected(self):
        documents = fixture_documents()
        documents["apkm/source-metadata-2632129.json"]["expected_languages"] = ["en"]
        with self.assertRaises(InventoryError):
            self.run_fixture(documents)

    def test_android_abi_aliases_are_normalized(self):
        report = self.run_fixture(fixture_documents())
        self.assertEqual(report["class_counts"]["abi"], 1)

    def test_sidecar_coverage_mismatch_is_rejected(self):
        documents = fixture_documents()
        documents["apkm/stamp-sidecars/index.json"]["files"].pop()
        with self.assertRaises(InventoryError):
            self.run_fixture(documents)

    def test_package_audit_byte_total_mismatch_is_rejected(self):
        documents = fixture_documents()
        documents["apkm/package-audit-2632129.json"]["summary"]["split_apk_bytes"] = 601
        with self.assertRaises(InventoryError):
            self.run_fixture(documents)

    def test_missing_base_apk_cannot_be_marked_complete(self):
        documents = fixture_documents()
        documents["apkm/all-splits-index.json"]["base_apk_received"] = False
        documents["apkm/all-splits-index.json"]["release_set_status"] = "COMPLETE"
        documents["apkm/package-audit-2632129.json"]["summary"]["missing_payloads"] = ["base.apk"]
        with self.assertRaises(InventoryError):
            self.run_fixture(documents)


if __name__ == "__main__":
    unittest.main()
