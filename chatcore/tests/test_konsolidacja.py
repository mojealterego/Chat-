"""Spójność dokumentacji konsolidacji z rejestrem integracji 235."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class KonsolidacjaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rejestr = json.loads(
            (ROOT / "docs/integracja-wszystkich.json").read_text("utf-8"))
        cls.status = (ROOT / "docs/STATUS.md").read_text("utf-8")
        cls.readme = (ROOT / "README.md").read_text("utf-8")
        kt_dir = (ROOT / "gamebuilder/android/app/src/main/java/pl/"
                  "mojealterego/chatplus/gamebuilder")
        cls.main = "\n".join(
            p.read_text("utf-8") for p in sorted(kt_dir.glob("*.kt")))

    def test_rejestr_235_i_fale(self):
        self.assertEqual(self.rejestr["pozycji"], 235)
        self.assertEqual(sum(self.rejestr["fale"].values()), 235)
        self.assertEqual(sum(self.rejestr["moduly"].values()), 235)

    def test_status_zgadza_sie_z_rejestrem(self):
        for fala, n in self.rejestr["fale"].items():
            self.assertIn(f"| {fala} | {n} |", self.status)
        for modul, n in self.rejestr["moduly"].items():
            self.assertIn(f"{modul} {n}", self.status)
        self.assertIn("235/235", self.status)

    def test_readme_i_nawigacja_modulow(self):
        for label in ["Czat", "Game Builder", "App Builder", "Foto",
                      "Wideo", "Integracja 235"]:
            self.assertIn(label, self.readme)
            self.assertIn(label, self.main)
        self.assertIn("docs/STATUS.md", self.readme)

    def test_license_decyzja_andrzeja(self):
        # decyzja 2026-12-30: kontynuować bez LICENSE
        self.assertIn("bez LICENSE", self.status)
        self.assertIn("bez LICENSE", self.readme)
        self.assertFalse((ROOT / "LICENSE").exists())


if __name__ == "__main__":
    unittest.main()
