"""Testy fali 4: pokrycie 31/31 i lacznie 235/235."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load(name):
    return json.loads((ROOT / "docs" / name).read_text(encoding="utf-8"))


class TestPokrycie(unittest.TestCase):
    def test_31_na_31(self):
        src = _load("integracja-wszystkich.json")["pozycje"]
        fala4 = {p["nr"] for p in src if p["fala"] == 4}
        doc = _load("fala-4-integracja.json")
        self.assertEqual(doc["pozycji"], 31)
        self.assertEqual({p["nr"] for p in doc["pozycje"]}, fala4)
        for p in doc["pozycje"]:
            for pole in ("licencja", "kategoria_wdrozenia", "modul",
                         "kontrakt", "nastepny_krok", "status_wdrozenia"):
                self.assertTrue(p[pole], (p["nr"], pole))
            self.assertLessEqual(p["prio"], 2)

    def test_235_na_235(self):
        src = {p["nr"] for p in _load("integracja-wszystkich.json")["pozycje"]}
        razem = []
        for n, oczekiwane in ((1, 30), (2, 79), (3, 95), (4, 31)):
            doc = _load(f"fala-{n}-integracja.json")
            self.assertEqual(len(doc["pozycje"]), oczekiwane)
            razem += [p["nr"] for p in doc["pozycje"]]
        self.assertEqual(len(razem), 235)
        self.assertEqual(set(razem), src)

    def test_md_i_podsumowanie(self):
        md = (ROOT / "docs/FALA-4-INTEGRACJA.md").read_text(encoding="utf-8")
        rows = [l for l in md.splitlines()
                if l.startswith("| ") and l.split("|")[1].strip().isdigit()]
        self.assertEqual(len(rows), 31)
        pod = (ROOT / "docs/INTEGRACJA-PODSUMOWANIE.md").read_text(encoding="utf-8")
        self.assertIn("235/235", pod)


if __name__ == "__main__":
    unittest.main()
