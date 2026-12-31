import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import sbom_notice


class SbomNoticeTests(unittest.TestCase):
    def test_checked_in_sbom_and_notice_are_deterministic(self):
        result = sbom_notice.validate(ROOT)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["components"], 37)

    def test_sbom_is_cyclonedx_and_contains_required_metadata(self):
        data = json.loads((ROOT / sbom_notice.SBOM).read_text(encoding="utf-8"))
        self.assertEqual(data["bomFormat"], "CycloneDX")
        self.assertEqual(data["specVersion"], "1.5")
        self.assertEqual(data["metadata"]["component"]["name"], "Chat+")
        self.assertEqual(len(data["components"]), 37)
        for component in data["components"]:
            self.assertTrue(component["version"])
            self.assertTrue(component["licenses"])
            self.assertIn("chatplus:attribution",
                          {p["name"] for p in component["properties"]})

    def test_unlicensed_or_unpinned_component_is_rejected(self):
        with self.assertRaises(ValueError):
            sbom_notice.component({"repo": "bad", "license_id": "NOASSERTION",
                                   "wersja_commit": "abc", "atrybucja_notice": "x",
                                   "modul": "x", "fala": 1, "prio": 1,
                                   "status_przypiecia": "pinned"})


if __name__ == "__main__":
    unittest.main()
