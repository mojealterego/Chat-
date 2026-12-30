import json
import tempfile
import unittest
from pathlib import Path

from chatcore.release_gate import (
    FAIL, PASS, WAIT, check_release, main, report)

MAIN = ("gamebuilder/android/app/src/main/java/pl/mojealterego/"
        "chatplus/gamebuilder/MainActivity.kt")


def make_tree(root: Path) -> None:
    """Minimalne drzewo repo przechodzace bramki lokalne."""
    files = {
        "chatcore/tests/test_a.py": "",
        "gamebuilder/tests/test_b.py": "",
        "appbuilder/tests/test_c.py": "",
        "gamebuilder/android/ci/check_16kb.py": "",
        "gamebuilder/android/app/build.gradle.kts": "",
        "gamebuilder/android/app/src/main/cpp/CMakeLists.txt":
            'add_link_options("-Wl,-z,max-page-size=16384")',
        "gamebuilder/policy.py":
            "def check_project(doc, disclosure_shown, "
            "report_enabled): pass",
        MAIN: "contentDescription heading() A11yButton zgłaszanie",
        "NOTICE": "naglowek\n- a 1111111 (MIT)\n- b 2222222 (MIT)\n",
        "docs/przypinanie-wersji.json": json.dumps({"pozycje": [
            {"repo": "a", "wersja_commit": "1111111"},
            {"repo": "b", "wersja_commit": "2222222"}]}),
        "chatcore/privacy.py": "",
        "chatcore/accessibility.py": "",
        "chatcore/performance.py":
            "BUDGETS = {}\nTOTAL_SIZE_BUDGET_MB = 150.0\n"
            "def thermal_decision(): pass",
        "chatcore/catalog.py": 'base = {"sha256": None}',
    }
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")


def by_id(gates):
    return {g.id: g for g in gates}


class TestBramkiWydania(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        make_tree(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def test_lokalne_przechodza_zewnetrzne_czekaja(self):
        gates = by_id(check_release(self.root))
        for gid in ("testy", "ai_policy", "notice", "prywatnosc",
                    "dostepnosc", "wydajnosc"):
            self.assertEqual(gates[gid].status, PASS, gid)
        for gid in ("16kb", "urzadzenie", "wagi_gguf", "ndk"):
            self.assertEqual(gates[gid].status, WAIT, gid)
        self.assertEqual(len(gates), 10)

    def test_brak_notice_fail(self):
        (self.root / "NOTICE").unlink()
        gates = by_id(check_release(self.root))
        self.assertEqual(gates["notice"].status, FAIL)

    def test_nieprzypieta_pozycja_fail(self):
        p = self.root / "docs/przypinanie-wersji.json"
        p.write_text(json.dumps({"pozycje": [
            {"repo": "a", "wersja_commit": "1111111"},
            {"repo": "b"}]}), encoding="utf-8")
        gates = by_id(check_release(self.root))
        self.assertEqual(gates["notice"].status, FAIL)

    def test_license_wbrew_decyzji_fail(self):
        (self.root / "LICENSE").write_text("MIT", encoding="utf-8")
        gates = by_id(check_release(self.root))
        self.assertEqual(gates["prywatnosc"].status, FAIL)

    def test_sekret_w_repo_fail(self):
        (self.root / ".env").write_text("X=1", encoding="utf-8")
        gates = by_id(check_release(self.root))
        self.assertEqual(gates["prywatnosc"].status, FAIL)

    def test_brak_flagi_16kb_fail(self):
        p = self.root / ("gamebuilder/android/app/src/main/cpp/"
                         "CMakeLists.txt")
        p.write_text("", encoding="utf-8")
        gates = by_id(check_release(self.root))
        self.assertEqual(gates["16kb"].status, FAIL)

    def test_dowod_urzadzenia_zamyka_bramke(self):
        p = self.root / "docs/WYDANIE-URZADZENIE.md"
        p.write_text("APK zainstalowany, TalkBack OK",
                     encoding="utf-8")
        gates = by_id(check_release(self.root))
        self.assertEqual(gates["urzadzenie"].status, PASS)

    def test_wagi_zweryfikowane_przechodza(self):
        (self.root / "chatcore/catalog.py").write_text(
            'base = {"sha256": "abc"}', encoding="utf-8")
        gates = by_id(check_release(self.root))
        self.assertEqual(gates["wagi_gguf"].status, PASS)

    def test_raport_i_kody_wyjscia(self):
        text = report(check_release(self.root))
        self.assertIn("6 przeszlo", text)
        self.assertIn("4 czeka", text)
        self.assertEqual(main(["--root", str(self.root)]), 0)
        self.assertEqual(
            main(["--root", str(self.root), "--strict"]), 2)
        (self.root / "NOTICE").unlink()
        self.assertEqual(main(["--root", str(self.root)]), 1)

    def test_json(self):
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(["--root", str(self.root), "--json"])
        data = json.loads(buf.getvalue())
        self.assertEqual(len(data), 10)
        self.assertEqual({d["status"] for d in data}, {PASS, WAIT})


if __name__ == "__main__":
    unittest.main()
