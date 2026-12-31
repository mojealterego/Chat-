"""Audyt statyczny podzialu MainActivity.kt na pliki modulow.

Bez buildu APK: ten sam pakiet, brak duplikatow deklaracji
najwyzszego poziomu, kazdy import uzyty, symbole miedzy plikami
jako internal, surowe Button tylko w wrapperach UiCommon.kt,
MainActivity.kt krotki (przygotowanie pod build).
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KT_DIR = (ROOT / "gamebuilder/android/app/src/main/java/pl/"
          "mojealterego/chatplus/gamebuilder")
EXPECTED = {
    "MainActivity.kt", "Strings.kt", "UiCommon.kt", "ModuleCards.kt",
    "GameBuilderCards.kt", "AgentCards.kt", "AppChatCards.kt",
}
DECL = re.compile(
    r"^(?:internal |private )?(?:fun|object|class|data class|enum class)"
    r"\s+([A-Za-z_][A-Za-z0-9_]*)", re.M)


def sources():
    return {p.name: p.read_text("utf-8")
            for p in sorted(KT_DIR.glob("*.kt"))}


class TestPodzialAndroid(unittest.TestCase):
    def test_pliki_modulow_istnieja(self):
        self.assertTrue(EXPECTED.issubset(sources().keys()))

    def test_ten_sam_pakiet(self):
        for name, src in sources().items():
            self.assertTrue(
                src.startswith(
                    "package pl.mojealterego.chatplus.gamebuilder"),
                name)

    def test_brak_duplikatow_deklaracji(self):
        seen = {}
        for name, src in sources().items():
            for sym in DECL.findall(src):
                self.assertNotIn(sym, seen, f"{sym}: {seen.get(sym)} i {name}")
                seen[sym] = name
        self.assertIn("MainActivity", seen)
        self.assertIn("Strings", seen)

    def test_importy_uzyte_i_bez_duplikatow(self):
        for name, src in sources().items():
            imports = re.findall(r"^import\s+([\w.]+)$", src, re.M)
            self.assertEqual(len(imports), len(set(imports)), name)
            body = re.sub(r"^import\s+[\w.]+$", "", src, flags=re.M)
            for imp in imports:
                sym = imp.split(".")[-1]
            if sym in ("getValue", "setValue"):
                continue  # delegat `by remember`
                if sym in ("getValue", "setValue"):
                    continue  # delegat `by remember`
                self.assertRegex(body, r"\b" + re.escape(sym) + r"\b",
                                 f"{name}: nieuzyty import {imp}")

    def test_symbole_miedzy_plikami_internal(self):
        srcs = sources()
        decl_file = {}
        for name, src in srcs.items():
            for sym in DECL.findall(src):
                decl_file[sym] = name
        for name, src in srcs.items():
            for sym, owner in decl_file.items():
                if owner != name and re.search(r"\b" + sym + r"\b", src):
                    self.assertTrue(
                        re.search(r"^internal (?:fun|object|class|data class|"
                                  r"enum class|interface)\s+"
                                  + sym + r"\b", srcs[owner], re.M),
                        f"{sym} uzywany w {name}, deklaracja w {owner}")

    def test_surowe_button_tylko_wrappery(self):
        for name, src in sources().items():
            if name == "UiCommon.kt":
                continue
            self.assertNotRegex(src, r"(?<![A-Za-z])Button\s*\(", name)
            self.assertNotRegex(src, r"(?<![A-Za-z])OutlinedButton\s*\(",
                                name)

    def test_main_activity_krotki(self):
        lines = sources()["MainActivity.kt"].splitlines()
        self.assertLess(len(lines), 300)


if __name__ == "__main__":
    unittest.main()
