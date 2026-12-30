import copy
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import policy
import preview

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "examples" / "mala-gra-2d.json"


def load():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


QTE_DOC = {
    "ir_version": "1.0",
    "project": {"id": "qte", "title": "QTE", "tier": "tier1_2d"},
    "start_scene": "most",
    "variables": [{"id": "odwaga", "type": "int", "initial": 1}],
    "logic_nodes": [{"id": "qte-most", "kind": "qte",
                     "params": {"window_ms": 2500}}],
    "scenes": [
        {"id": "most", "kind": "level", "title": "Most",
         "logic": ["qte-most"], "next": "brzeg",
         "fail_forward": "rzeka"},
        {"id": "rzeka", "kind": "dialogue", "title": "Rzeka",
         "choices": [
             {"id": "ukryty", "label": "Ukryty", "target": "brzeg",
              "invisible": True, "condition": "odwaga >= 5"},
             {"id": "wspinaj", "label": "Wspinaj sie", "target": "brzeg",
              "set": {"odwaga": {"add": 1}}}]},
        {"id": "brzeg", "kind": "ending", "title": "Brzeg"},
    ],
    "assets": [], "provenance": {"ai_assets": []},
}


class TestCondition(unittest.TestCase):
    def test_evaluate(self):
        v = {"klucz": True, "monety": 7}
        self.assertTrue(preview.evaluate_condition("", v))
        self.assertTrue(preview.evaluate_condition("klucz == true", v))
        self.assertTrue(preview.evaluate_condition(
            "monety >= 5 and not klucz == false", v))
        self.assertFalse(preview.evaluate_condition(
            "(monety < 5 or klucz == false)", v))

    def test_unknown_variable_and_garbage(self):
        with self.assertRaises(preview.PreviewError):
            preview.evaluate_condition("brak == 1", {})
        with self.assertRaises(preview.PreviewError):
            preview.evaluate_condition("klucz == true; import os",
                                       {"klucz": True})


class TestPreview(unittest.TestCase):
    def test_play_example_to_light_ending(self):
        session = preview.play_script(
            load(), ["graj", "wez-klucz", "drzwi", "dalej"])
        self.assertTrue(session.finished)
        self.assertEqual(session.current["id"], "ending-swiatlo")
        self.assertTrue(session.variables["klucz"])
        self.assertEqual(session.variables["monety"], 3)

    def test_condition_hides_choice(self):
        session = preview.PreviewSession(load())
        session.choose("graj")
        ids = [c["id"] for c in session.available_choices()]
        self.assertNotIn("drzwi", ids)      # klucz == false
        self.assertIn("wez-klucz", ids)
        with self.assertRaises(preview.PreviewError):
            session.choose("drzwi")

    def test_qte_fail_forward_and_success(self):
        fail = preview.PreviewSession(copy.deepcopy(QTE_DOC))
        self.assertTrue(fail.has_qte())
        self.assertEqual(fail.qte_window_ms(), 2500)
        fail.qte(False)
        self.assertEqual(fail.current["id"], "rzeka")   # nie koniec gry
        fail.choose("wspinaj")
        self.assertTrue(fail.finished)
        ok = preview.PreviewSession(copy.deepcopy(QTE_DOC))
        ok.qte(True)
        self.assertEqual(ok.current["id"], "brzeg")

    def test_invisible_choice_auto_when_no_visible(self):
        doc = copy.deepcopy(QTE_DOC)
        doc["variables"][0]["initial"] = 9
        doc["scenes"][1]["choices"] = [
            c for c in doc["scenes"][1]["choices"] if c.get("invisible")]
        session = preview.PreviewSession(doc)
        session.qte(False)   # rzeka: tylko wybor niewidoczny, spelniony
        self.assertEqual(session.current["id"], "brzeg")

    def test_snapshot_restore(self):
        session = preview.PreviewSession(load())
        session.choose("graj")
        snap = session.snapshot()
        session.choose("odpusc")
        self.assertTrue(session.finished)
        session.restore(snap)
        self.assertFalse(session.finished)
        self.assertEqual(session.current["id"], "poziom1")


class TestPolicy(unittest.TestCase):
    def test_filter_blocks_and_allows(self):
        self.assertFalse(policy.filter_text(
            "zrob deepfake jej zdjecia")["allowed"])
        self.assertTrue(policy.filter_text(
            "gra noir o zemscie i latarni")["allowed"])

    def test_audit_entry_hides_prompt(self):
        entry = policy.audit_entry("tajny prompt",
                                   policy.filter_text("ok"), "2026-12-30")
        self.assertNotIn("tajny", json.dumps(entry))
        self.assertEqual(len(entry["prompt_sha256"]), 64)

    def test_gate_ai_project(self):
        doc = load()
        doc["assets"].append({"id": "okladka", "kind": "sprite",
                              "origin": "generated_ai", "license": "own"})
        blocked = policy.check_project(doc, disclosure_shown=False,
                                       report_enabled=False)
        self.assertFalse(blocked["ok"])
        self.assertGreaterEqual(len(blocked["errors"]), 3)
        doc["provenance"]["ai_assets"].append(
            {"asset_id": "okladka", "tool": "lokalny", "license": "MIT"})
        ok = policy.check_project(doc, disclosure_shown=True,
                                  report_enabled=True)
        self.assertTrue(ok["ok"], ok)

    def test_gate_no_ai_passes(self):
        result = policy.check_project(load(), disclosure_shown=False,
                                      report_enabled=False)
        self.assertTrue(result["ok"])


if __name__ == "__main__":
    unittest.main()
