import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "chatcore"))
from pinning import gate, load_pins, notice  # noqa: E402

PINS = load_pins(ROOT / "docs" / "przypinanie-wersji.json")


class PinningTests(unittest.TestCase):
    def test_37_positions(self):
        self.assertEqual(len(PINS), 37)
        self.assertEqual(len({p["nr"] for p in PINS}), 37)

    def test_pinned_and_intake_split(self):
        pinned = [p for p in PINS if p["wersja_commit"]]
        intake = [p for p in PINS if not p["wersja_commit"]]
        self.assertEqual(len(pinned), 37)
        self.assertEqual(len(intake), 0)
        for p in intake:
            self.assertIn("do intake", p["status_przypiecia"])

    def test_every_position_has_license_module_attribution(self):
        for p in PINS:
            self.assertTrue(p["license_id"], p["repo"])
            self.assertTrue(p["modul"], p["repo"])
            self.assertIn(p["repo"], p["atrybucja_notice"])

    def test_gate_blocks_only_unpinned(self):
        blocks = gate(PINS)
        self.assertEqual(len(blocks), 0)
        for b in blocks:
            self.assertIn("brak przypiętej wersji", b)

    def test_notice_only_pinned(self):
        text = notice(PINS)
        entries = [ln for ln in text.splitlines() if ln.startswith("- ")]
        self.assertEqual(len(entries), 37)
        self.assertIn("llama.cpp", text)
        self.assertIn("- Llamatik", text)  # po intake 2026-12-30 w NOTICE

    def test_notice_file_matches_generated(self):
        on_disk = (ROOT / "NOTICE").read_text(encoding="utf-8")
        self.assertEqual(on_disk, notice(PINS))

    def test_json_totals(self):
        data = json.loads((ROOT / "docs" / "przypinanie-wersji.json")
                          .read_text(encoding="utf-8"))
        self.assertEqual(data["pozycji"], 37)
        self.assertEqual(data["przypietych"] + data["do_intake"], 37)


if __name__ == "__main__":
    unittest.main()
