import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from godot_export import (build_mind_map, build_smart_assets,  # noqa: E402
                          export_project, validate_export)
from wizard import create_project as build_project  # noqa: E402

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class GodotExportTest(unittest.TestCase):
    def export(self, doc):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        errors = export_project(doc, tmp.name)
        self.assertEqual(errors, [])
        return Path(tmp.name)

    def test_example_mala_gra(self):
        doc = json.loads((EXAMPLES / "mala-gra-2d.json")
                         .read_text(encoding="utf-8"))
        out = self.export(doc)
        self.assertIn('run/main_scene="res://scenes/menu.tscn"',
                      (out / "project.godot").read_text())
        self.assertTrue((out / "assets" / "bohater.svg").is_file())
        script = (out / "scripts" / "poziom1.gd").read_text()
        self.assertIn("GameState.klucz == true", script)
        self.assertIn("scripts/logic/fizyka-skoku.gd",
                      json.loads((out / "export-manifest.json")
                                 .read_text())["files"])

    def test_wizard_archetypes(self):
        for arch in ("runner", "platformer2d", "puzzle", "narrative"):
            with self.subTest(arch=arch):
                out = self.export(build_project("Test", arch, "noir",
                                                "tier1_2d"))
                self.assertEqual(validate_export(out), [])

    def test_kreator_narracyjna_invisible_choice_no_button(self):
        doc = json.loads((EXAMPLES / "kreator-narracyjna.json")
                         .read_text(encoding="utf-8"))
        out = self.export(doc)
        tscn = (out / "scenes" / "rozdzial1.tscn").read_text()
        self.assertNotIn("Btn_milczenie", tscn)
        self.assertIn("Btn_szczerze", tscn)

    def test_mind_map_and_smart_assets(self):
        doc = json.loads((EXAMPLES / "mala-gra-2d.json")
                         .read_text(encoding="utf-8"))
        mm = build_mind_map(doc)
        self.assertEqual(len(mm["nodes"]), len(doc["scenes"]))
        self.assertTrue(any(e["label"] == "next" for e in mm["edges"]))
        sa = build_smart_assets(doc)["smart_assets"]
        bohater = next(a for a in sa if a["id"] == "bohater")
        self.assertIn("poziom1", bohater["scenes"])
        self.assertTrue(bohater["logic"])

    def test_validate_export_catches_damage(self):
        doc = json.loads((EXAMPLES / "mala-gra-2d.json")
                         .read_text(encoding="utf-8"))
        out = self.export(doc)
        (out / "scenes" / "finale.tscn").unlink()
        errors = validate_export(out)
        self.assertTrue(any("finale" in e for e in errors))

    def test_invalid_ir_rejected(self):
        doc = {"ir_version": "1.0", "project": {"title": "X"},
               "start_scene": "brak", "scenes": []}
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(export_project(doc, tmp))


if __name__ == "__main__":
    unittest.main()
