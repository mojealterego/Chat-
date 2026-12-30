"""Testy fali 3: pokrycie 95/95 + moduły foto/wideo/assetów."""
import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from chatcore.assets import AssetEntry, AssetRegistry, classify
from chatcore.photo import (EditOp, EditRecipe, PhotoBatchQueue,
                            parse_exif_jpeg, strip_gps)
from chatcore.video import Shot, VideoTimeline


class TestPokrycie(unittest.TestCase):
    def test_95_na_95(self):
        src = json.loads((ROOT / "docs/integracja-wszystkich.json")
                         .read_text(encoding="utf-8"))["pozycje"]
        fala3 = {p["nr"] for p in src if p["fala"] == 3}
        doc = json.loads((ROOT / "docs/fala-3-integracja.json")
                         .read_text(encoding="utf-8"))
        self.assertEqual(doc["pozycji"], 95)
        self.assertEqual({p["nr"] for p in doc["pozycje"]}, fala3)
        self.assertEqual(len(doc["pozycje"]), 95)
        for p in doc["pozycje"]:
            for pole in ("licencja", "kategoria_wdrozenia", "modul",
                         "kontrakt", "nastepny_krok", "status_wdrozenia"):
                self.assertTrue(p[pole], (p["nr"], pole))
            self.assertEqual(p["prio"], 3)

    def test_md_ma_95_wierszy(self):
        md = (ROOT / "docs/FALA-3-INTEGRACJA.md").read_text(encoding="utf-8")
        rows = [l for l in md.splitlines()
                if l.startswith("| ") and l.split("|")[1].strip().isdigit()]
        self.assertEqual(len(rows), 95)


def _jpeg_z_exif() -> bytes:
    # TIFF little-endian: Make="Canon", Orientation=1
    make = b"Canon\x00"
    entries = [(0x010F, 2, len(make), None), (0x0112, 3, 1, 1)]
    header = b"II*\x00" + struct.pack("<I", 8)
    ifd = struct.pack("<H", len(entries))
    data_off = 8 + 2 + len(entries) * 12 + 4
    for tag, typ, num, val in entries:
        if tag == 0x010F:
            ifd += struct.pack("<HHI", tag, typ, num) + struct.pack("<I", data_off)
        else:
            ifd += struct.pack("<HHI", tag, typ, num) + struct.pack("<H", val) + b"\x00\x00"
    ifd += struct.pack("<I", 0)
    tiff = header + ifd + make
    app1 = b"Exif\x00\x00" + tiff
    return b"\xff\xd8\xff\xe1" + struct.pack(">H", len(app1) + 2) + app1 + b"\xff\xd9"


class TestFoto(unittest.TestCase):
    def test_exif(self):
        exif = parse_exif_jpeg(_jpeg_z_exif())
        self.assertEqual(exif["make"], "Canon")
        self.assertEqual(exif["orientation"], 1)
        self.assertEqual(parse_exif_jpeg(b"nie jpeg"), {})
        self.assertNotIn("gps_lat", strip_gps({"gps_lat": 1, "make": "X"}))

    def test_receptura_i_kolejka(self):
        q = PhotoBatchQueue()
        r = EditRecipe("a.jpg", [EditOp("crop", {"x": 0, "y": 0, "w": 10, "h": 10}),
                                 EditOp("export", {"format": "jpeg"})])
        q.add(r)
        q.add(r)  # deduplikacja
        self.assertEqual(len(q.jobs), 1)
        wynik = q.run(lambda recipe: None)
        self.assertEqual(wynik, {"done": 1, "failed": 0, "total": 1})
        with self.assertRaises(ValueError):
            q.add(EditRecipe("b.jpg", [EditOp("rotate", {"degrees": 45})]))
        with self.assertRaises(ValueError):
            q.add(EditRecipe("c.jpg", [], destructive=True))

    def test_kolejka_ponawia_i_zglasza_blad(self):
        q = PhotoBatchQueue(max_attempts=2)
        q.add(EditRecipe("a.jpg", [EditOp("sharpen")]))
        proby = []

        def handler(recipe):
            proby.append(1)
            raise RuntimeError("adapter padł")

        wynik = q.run(handler)
        self.assertEqual(wynik["failed"], 1)
        self.assertEqual(len(proby), 2)


class TestWideo(unittest.TestCase):
    def test_os_czasu(self):
        t = VideoTimeline("Montaż", fps=25)
        t.add(Shot("a.mp4", 0, 2, 7, "otwarcie"))
        t.add(Shot("b.mp4", 5, 0, 3, "rozwinięcie"))
        self.assertEqual(t.validate(), [])
        self.assertEqual(t.duration_s, 8)
        self.assertEqual(t.gaps(), [])
        edl = t.to_edl()
        self.assertIn("TITLE: Montaż", edl)
        self.assertIn("a.mp4", edl)

    def test_nakladka_i_podzial(self):
        t = VideoTimeline("X")
        t.add(Shot("a.mp4", 0, 0, 10))
        t.add(Shot("b.mp4", 5, 0, 5))
        self.assertTrue(any("nakładka" in e for e in t.validate()))
        t2 = VideoTimeline("Y")
        t2.add(Shot("a.mp4", 0, 10, 20))
        t2.split(0, 4)
        self.assertEqual([s.duration_s for s in t2.shots], [4, 6])
        self.assertEqual(t2.validate(), [])


class TestAssety(unittest.TestCase):
    def test_klasyfikacja_i_bramka(self):
        self.assertEqual(classify("MIT"), "permissive")
        self.assertEqual(classify("GPL-3.0"), "copyleft")
        self.assertEqual(classify(""), "unknown")
        reg = AssetRegistry()
        reg.add(AssetEntry("ikona-start", "icon", "Apache-2.0",
                           version="1.0", attribution="Google"))
        reg.add(AssetEntry("czcionka-x", "font", "GPL-3.0", version="2"))
        reg.add(AssetEntry("doc-y", "doc", "", version="1"))
        blocks = reg.gate()
        self.assertEqual(len(blocks), 2)
        notice = reg.notice()
        self.assertIn("ikona-start", notice)
        self.assertNotIn("czcionka-x", notice)

    def test_ccby_wymaga_atrybucji(self):
        reg = AssetRegistry()
        reg.add(AssetEntry("tekst", "doc", "CC-BY-4.0", version="1"))
        self.assertEqual(len(reg.gate()), 1)
        reg.entries[0].attribution = "Autor"
        self.assertEqual(reg.gate(), [])


if __name__ == "__main__":
    unittest.main()
