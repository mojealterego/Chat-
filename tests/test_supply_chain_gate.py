import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import supply_chain_gate


class SupplyChainGateTests(unittest.TestCase):
    def test_manifest_covers_all_declared_gradle_inputs(self):
        result = supply_chain_gate.validate(ROOT)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["declared_dependencies"], 24)
        self.assertEqual(result["unresolved"], 0)

    def test_gradle_wrapper_has_pinned_checksum(self):
        wrapper = supply_chain_gate.wrapper(ROOT)
        self.assertEqual(wrapper["version"], "9.6.0")
        self.assertEqual(len(wrapper["sha256"]), 64)

    def test_strict_gate_accepts_materialized_artifacts(self):
        result = supply_chain_gate.validate(ROOT, strict=True)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["unresolved"], 0)


if __name__ == "__main__":
    unittest.main()
