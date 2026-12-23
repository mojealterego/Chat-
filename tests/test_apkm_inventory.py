import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = json.loads((ROOT / "apkm/all-splits-index.json").read_text(encoding="utf-8"))
SOURCE = json.loads((ROOT / "apkm/source-metadata-2632129.json").read_text(encoding="utf-8"))


def entries_by_type(kind):
    return [item for item in INDEX["splits"] if item["classification"] == kind]


class ApkInventoryContractTests(unittest.TestCase):
    def test_inventory_has_36_unique_split_identities(self):
        entries = INDEX["splits"]
        self.assertEqual(INDEX["received_split_count"], 36)
        self.assertEqual(INDEX["unique_split_count"], 36)
        self.assertEqual(len(entries), 36)
        identities = [entry["split"] for entry in entries]
        self.assertEqual(len(identities), len(set(identities)))

    def test_expected_locales_are_all_present(self):
        actual = {item["split"].replace("config.", "") for item in entries_by_type("locale")}
        self.assertEqual(actual, set(SOURCE["expected_languages"]))
        self.assertEqual(INDEX["coverage"]["languages_received"], 25)
        self.assertTrue(INDEX["coverage"]["language_coverage_complete"])

    def test_expected_density_and_abi_coverage(self):
        densities = {item["split"].replace("config.", "") for item in entries_by_type("density")}
        raw_abis = {item["split"].replace("config.", "") for item in entries_by_type("abi")}
        aliases = {"arm64_v8a": "arm64-v8a", "armeabi_v7a": "armeabi-v7a"}
        abis = {aliases.get(item, item) for item in raw_abis}
        self.assertEqual(densities, {"ldpi", "mdpi", "hdpi", "tvdpi", "xhdpi", "xxhdpi", "xxxhdpi"})
        self.assertEqual(abis, set(SOURCE["expected_abis"]))
        self.assertTrue(INDEX["coverage"]["density_coverage_complete"])
        self.assertTrue(INDEX["coverage"]["abi_coverage_complete"])

    def test_every_hash_and_batch_label_is_valid(self):
        for item in INDEX["splits"]:
            self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")
            self.assertIn(item["batch"], {"001", "002", "003"})
            self.assertGreater(item["size_bytes"], 0)

    def test_release_identity_and_minimum_sdk(self):
        self.assertEqual(INDEX["package"], SOURCE["package"])
        self.assertEqual(INDEX["version_code"], SOURCE["version_code"])
        self.assertEqual(INDEX["min_sdk"], SOURCE["min_api"])

    def test_missing_base_keeps_release_gate_incomplete(self):
        self.assertFalse(INDEX["base_apk_received"])
        self.assertEqual(INDEX["release_set_status"], "INCOMPLETE")


if __name__ == "__main__":
    unittest.main()
