import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = json.loads((ROOT / "apkm/package-audit-2632129.json").read_text(encoding="utf-8"))
SPLITS = json.loads((ROOT / "apkm/all-splits-index.json").read_text(encoding="utf-8"))


class ApkPackageAuditTests(unittest.TestCase):
    def test_signed_manifest_has_40_entries_and_only_base_apk_is_missing(self):
        summary = REPORT["summary"]
        self.assertEqual(summary["expected_manifest_payloads"], 40)
        self.assertEqual(summary["received_manifest_payloads"], 39)
        self.assertEqual(summary["manifest_payload_digests_pass"], 39)
        self.assertEqual(summary["manifest_payload_mismatches"], 0)
        self.assertEqual(summary["missing_payloads"], ["base.apk"])
        self.assertEqual(summary["release_status"], "INCOMPLETE")

    def test_each_payload_record_has_a_valid_manifest_sha1(self):
        payloads = REPORT["manifest_payload_files"]
        self.assertEqual(len(payloads), 40)
        names = [item["name"] for item in payloads]
        self.assertEqual(len(names), len(set(names)))
        split_names = {item["filename"] for item in SPLITS["splits"]}
        manifest_split_names = {name for name in names if name.endswith(".apk") and name != "base.apk"}
        self.assertEqual(manifest_split_names, split_names)
        for item in payloads:
            self.assertRegex(item["manifest_sha1"], r"^[A-Za-z0-9+/]{27}=$")
        present = [item for item in payloads if item["status"] == "PASS"]
        self.assertEqual(len(present), 39)
        for item in present:
            self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")
            self.assertGreater(item["size_bytes"], 0)

    def test_meta_inf_signature_is_valid_but_certificate_trust_is_not_claimed(self):
        signature = REPORT["manifest_signature"]
        self.assertTrue(signature["cms_signature_valid"])
        self.assertFalse(signature["certificate_trust_validated"])
        self.assertEqual(signature["signer"], "APKMirror.com")
        self.assertEqual(signature["manifest_section_digests_pass"], 40)
        self.assertEqual(signature["manifest_section_digests_expected"], 40)

    def test_all_split_contracts_match_source_metadata(self):
        release = REPORT["release"]
        audit = REPORT["split_audit"]
        self.assertEqual(release["package"], "com.openai.chatgpt")
        self.assertEqual(release["version_code"], 2632129)
        self.assertTrue(audit["package_version_consistent"])
        self.assertTrue(audit["all_split_manifests_has_code_false"])
        self.assertEqual(audit["unique_split_ids"], 36)
        self.assertEqual(audit["zip_crc_pass"], 36)
        self.assertTrue(SPLITS["coverage"]["language_coverage_complete"])
        self.assertTrue(SPLITS["coverage"]["density_coverage_complete"])
        self.assertTrue(SPLITS["coverage"]["abi_coverage_complete"])

    def test_all_architectures_have_matching_hardened_native_libraries(self):
        audit = REPORT["split_audit"]
        self.assertEqual(audit["abi_library_counts"], {
            "arm64-v8a": 11,
            "armeabi-v7a": 11,
            "x86": 11,
            "x86_64": 11,
        })
        self.assertTrue(audit["library_name_sets_match"])
        self.assertTrue(audit["dt_needed_sets_match"])
        self.assertEqual(audit["elf_hardening"], {
            "non_executable_stack_rw": 44,
            "gnu_relro": 44,
            "bind_now": 44,
        })
        self.assertEqual(REPORT["summary"]["native_libraries"], 44)

    def test_image_and_dpi_inventory_is_complete(self):
        summary = REPORT["summary"]
        audit = REPORT["split_audit"]
        self.assertEqual(summary["raster_assets"], 1043)
        self.assertEqual(summary["raster_assets_decoded"], 1043)
        self.assertEqual(sum(audit["density_raster_breakdown"].values()), 1043)
        self.assertEqual(set(audit["density_raster_breakdown"]), {
            "ldpi", "mdpi", "hdpi", "tvdpi", "xhdpi", "xxhdpi", "xxxhdpi"
        })

    def test_receipt_totals_and_missing_base_digest_are_recorded(self):
        summary = REPORT["summary"]
        self.assertEqual(summary["expected_apkm_file_count"], 43)
        self.assertEqual(summary["received_apkm_file_count"], 42)
        self.assertEqual(summary["received_apkm_bytes"], 99861669)
        base = next(item for item in REPORT["manifest_payload_files"] if item["name"] == "base.apk")
        self.assertEqual(base["manifest_sha1"], "Y6kIoRZfGO388MA10LnLKOOJ9IY=")
        self.assertEqual(base["status"], "MISSING")

    def test_apkm_icon_and_installer_shortcut_are_not_chatplus_assets(self):
        assets = REPORT["package_assets"]
        self.assertEqual(assets["installer_shortcut"]["target"], "https://www.apkmirror.com/installer")
        self.assertFalse(assets["installer_shortcut"]["executed"])
        self.assertEqual(assets["package_icon"]["role"], "original third-party package asset; never substitute for Chat+ C+ branding")

    def test_all_received_non_apk_and_meta_inf_assets_are_hashed(self):
        assets = REPORT["package_assets"]
        self.assertEqual(set(assets), {"info_json", "installer_shortcut", "package_icon"})
        for item in assets.values():
            self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")
            self.assertGreater(item["size_bytes"], 0)
        self.assertEqual(len(REPORT["meta_inf_files"]), 3)
        for item in REPORT["meta_inf_files"]:
            self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()
