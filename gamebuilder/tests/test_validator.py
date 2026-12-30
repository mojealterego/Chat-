import copy
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from validator import validate  # noqa: E402

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "examples" / "mala-gra-2d.json"


def load():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


class ValidatorTests(unittest.TestCase):
    def test_example_is_valid(self):
        rep = validate(load())
        self.assertEqual(rep.errors, [])

    def test_dead_end_detected(self):
        doc = load()
        doc["scenes"].append({"id": "pulapka", "kind": "level", "title": "Pulapka"})
        doc["scenes"][0]["choices"].append(
            {"id": "x", "label": "X", "target": "pulapka"})
        rep = validate(doc)
        self.assertTrue(any("slepa uliczka" in e for e in rep.errors))

    def test_cycle_without_exit_is_softlock(self):
        doc = load()
        doc["scenes"] = [
            {"id": "a", "kind": "level", "title": "A", "next": "b"},
            {"id": "b", "kind": "level", "title": "B", "next": "a"},
            {"id": "end", "kind": "ending", "title": "Koniec"},
        ]
        doc["start_scene"] = "a"
        rep = validate(doc)
        self.assertTrue(any("softlock" in e for e in rep.errors))
        self.assertTrue(any("osiagalne" in e for e in rep.errors))

    def test_missing_reference_and_duplicate_id(self):
        doc = load()
        doc["scenes"][0]["choices"][0]["target"] = "nie-ma"
        doc["scenes"].append(copy.deepcopy(doc["scenes"][0]))
        rep = validate(doc)
        self.assertTrue(any("nieistniejacej sceny" in e for e in rep.errors))
        self.assertTrue(any("zdublowane id" in e for e in rep.errors))

    def test_ai_asset_requires_provenance(self):
        doc = load()
        doc["assets"][0]["origin"] = "generated_ai"
        rep = validate(doc)
        self.assertTrue(any("provenance" in e for e in rep.errors))
        doc["provenance"]["ai_assets"].append(
            {"asset_id": "tlo-wybrzeze", "tool": "local", "license": "MIT"})
        self.assertEqual(validate(doc).errors, [])

    def test_unreachable_scene_warns(self):
        doc = load()
        doc["scenes"].append(
            {"id": "sekret", "kind": "ending", "title": "Sekret"})
        rep = validate(doc)
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("nieosiagalna" in w for w in rep.warnings))


if __name__ == "__main__":
    unittest.main()
