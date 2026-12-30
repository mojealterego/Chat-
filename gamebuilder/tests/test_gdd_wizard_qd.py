import copy
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from gdd import SECTION_IDS, generate_gdd, validate_gdd  # noqa: E402
from validator import validate  # noqa: E402
from wizard import create_project  # noqa: E402


class GddTests(unittest.TestCase):
    def test_skeleton_has_16_sections_and_validates(self):
        doc = generate_gdd("Latarnia", "narrative", "noir", "tier1_2d",
                           brief="Opowiesc o latarni.")
        self.assertEqual([s["id"] for s in doc["sections"]], SECTION_IDS)
        self.assertEqual(len(doc["sections"]), 16)
        errors, warnings = validate_gdd(doc)
        self.assertEqual(errors, [])
        self.assertTrue(warnings)  # sekcje todo czekaja na czlowieka
        self.assertFalse(any(s["status"] == "approved"
                             for s in doc["sections"]))

    def test_missing_section_and_approved_without_content(self):
        doc = generate_gdd("X", "runner")
        doc["sections"] = doc["sections"][:-1]
        errors, _ = validate_gdd(doc)
        self.assertTrue(any("16" in e for e in errors))
        doc = generate_gdd("X", "runner")
        doc["sections"][3]["status"] = "approved"
        doc["sections"][3]["content"] = ""
        errors, _ = validate_gdd(doc)
        self.assertTrue(any("approved bez tresci" in e for e in errors))

    def test_bad_archetype_rejected(self):
        with self.assertRaises(ValueError):
            generate_gdd("X", "shooter3d")


class WizardTests(unittest.TestCase):
    def test_all_archetypes_pass_validator(self):
        for archetype in ("runner", "platformer2d", "puzzle", "narrative"):
            for tier in ("tier1_2d", "tier4_aaa"):
                doc = create_project("Testowa Gra", archetype, "noir", tier)
                rep = validate(doc)
                self.assertEqual(rep.errors, [], f"{archetype}/{tier}: {rep.errors}")
                self.assertEqual(doc["project"]["archetype"], archetype)

    def test_narrative_has_qte_fail_forward_and_invisible_choice(self):
        doc = create_project("Noir", "narrative")
        qte = [s for s in doc["scenes"]
               if any(n["id"] in s.get("logic", []) and n["kind"] == "qte"
                      for n in doc["logic_nodes"])]
        self.assertTrue(qte and all(s.get("fail_forward") for s in qte))
        invisible = [c for s in doc["scenes"] for c in s.get("choices", [])
                     if c.get("invisible")]
        self.assertTrue(invisible and all(c.get("condition") for c in invisible))


class QdValidatorTests(unittest.TestCase):
    def setUp(self):
        self.doc = create_project("Noir", "narrative")

    def test_qte_without_fail_forward_is_error(self):
        doc = copy.deepcopy(self.doc)
        for s in doc["scenes"]:
            s.pop("fail_forward", None)
        rep = validate(doc)
        self.assertTrue(any("fail_forward" in e for e in rep.errors))

    def test_invisible_choice_without_condition_is_error(self):
        doc = copy.deepcopy(self.doc)
        for s in doc["scenes"]:
            for c in s.get("choices", []):
                if c.get("invisible"):
                    c.pop("condition", None)
        rep = validate(doc)
        self.assertTrue(any("niewidoczny" in e for e in rep.errors))

    def test_undeclared_variable_in_condition_is_error(self):
        doc = copy.deepcopy(self.doc)
        doc["scenes"][1]["choices"][0]["condition"] = "nie_ma == true"
        rep = validate(doc)
        self.assertTrue(any("niezadeklarowanej zmiennej" in e
                            for e in rep.errors))

    def test_narrative_cycle_is_not_dag(self):
        doc = copy.deepcopy(self.doc)
        # rozdzial2 -> rozdzial1 zamyka cykl dialogow.
        doc["scenes"][2]["choices"].append(
            {"id": "wroc", "label": "Wroc", "target": "rozdzial1"})
        rep = validate(doc)
        self.assertTrue(any("nie jest DAG" in e for e in rep.errors))

    def test_scene_asset_budget_exceeded(self):
        doc = copy.deepcopy(self.doc)
        doc["assets"][0]["size_mb"] = 999
        rep = validate(doc)
        self.assertTrue(any("budzet assetow" in e for e in rep.errors))
        doc["project"]["scene_asset_budget_mb"] = 2000
        self.assertEqual(validate(doc).errors, [])


if __name__ == "__main__":
    unittest.main()
