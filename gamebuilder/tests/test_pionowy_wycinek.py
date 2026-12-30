"""Punkt 9: pionowy wycinek narracyjny na szablonie noir.

Treść własna przykładowa (fikcyjna detektyw Mara Wrona), nie osobista.
Wycinek musi przechodzić bramkę wydania .oxg i playtest do zakończenia.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oxg import pack_oxg, release_gate, verify_oxg
from preview import PreviewSession

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name):
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


class PionowyWycinekTest(unittest.TestCase):
    def setUp(self):
        self.doc = load("pionowy-wycinek-noir.json")
        self.gdd = load("gdd-pionowy-wycinek-noir.json")

    def test_release_gate_ok(self):
        gate = release_gate(self.doc, self.gdd)
        self.assertTrue(gate["ok"], gate["errors"])
        self.assertTrue(gate["checks"]["playtest"]["ok"])

    def test_three_endings(self):
        endings = [s for s in self.doc["scenes"]
                   if s.get("kind") == "ending"]
        self.assertEqual(len(endings), 3)

    def test_playtest_preview_to_ending(self):
        p = PreviewSession(self.doc)
        p.choose("graj")
        p.choose("szczerze")
        p.choose("negocjacje")
        self.assertEqual(p.scene()["kind"], "ending")

    def test_pack_oxg_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "mgla.oxg"
            manifest = pack_oxg(self.doc, out, self.gdd)
            self.assertGreater(len(manifest["files"]), 20)
            self.assertEqual(verify_oxg(out), [])

    def test_manifest_matches(self):
        m = load("pionowy-wycinek-noir.oxg-manifest.json")
        self.assertTrue(m["release_gate_ok"])
        self.assertEqual(m["project"]["id"], "mgla-nad-przystania")


if __name__ == "__main__":
    unittest.main()
