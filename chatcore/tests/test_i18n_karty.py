"""Karty modulow Androida podpiete pod katalog PL/EN.

Jedno zrodlo prawdy: chatcore/i18n.py. Obiekt Strings w
Strings.kt jest generowany z katalogu; te testy pilnuja
zgodnosci 1:1, uzycia kazdego klucza karty/modulu, braku
twardych tekstow UI poza katalogiem i przekazywania jezyka
do wszystkich kart.
"""

import re
import unittest
from pathlib import Path

from chatcore.i18n import STRINGS, t, validate_catalog

ROOT = Path(__file__).resolve().parents[2]
KT_DIR = (ROOT / "gamebuilder/android/app/src/main/java/pl/"
          "mojealterego/chatplus/gamebuilder")


def kotlin_strings() -> dict[str, dict[str, str]]:
    src = "\n".join(p.read_text(encoding="utf-8") for p in sorted(KT_DIR.glob("*.kt")))
    block = src[src.index("internal object Strings {"):]
    block = block[:block.index("\n}\n")]
    result: dict[str, dict[str, str]] = {}
    for lang in ("pl", "en"):
        section = block.split(f"val {lang}")[1]
        if lang == "pl":
            section = section.split("val en")[0]
        entries = re.findall(
            r'"((?:[^"\\]|\\.)*)" to "((?:[^"\\]|\\.)*)"', section)
        def unescape(v: str) -> str:
            return (v.replace("\\n", "\n").replace('\\"', '"')
                     .replace("\\$", "$").replace("\\\\", "\\"))
        result[lang] = {k: unescape(v) for k, v in entries}
    return result


class TestKatalogKart(unittest.TestCase):
    def test_katalog_spojny(self):
        self.assertEqual(validate_catalog(), [])
        self.assertEqual(len(STRINGS["pl"]), len(STRINGS["en"]))

    def test_karty_maja_oba_jezyki(self):
        karty = [k for k in STRINGS["pl"] if k.startswith("karta.")]
        self.assertGreaterEqual(len(karty), 90)
        for key in karty:
            self.assertTrue(STRINGS["pl"][key].strip(), key)
            self.assertTrue(STRINGS["en"][key].strip(), key)

    def test_en_nie_jest_kopia_pl(self):
        # Nazwy wlasne moga byc identyczne (App Builder, TTS...),
        # ale wiekszosc kart musi miec prawdziwe tlumaczenie.
        karty = [k for k in STRINGS["pl"] if k.startswith("karta.")]
        rozne = [k for k in karty
                 if STRINGS["pl"][k] != STRINGS["en"][k]]
        self.assertGreater(len(rozne), len(karty) * 0.8)

    def test_placeholdery_kart(self):
        self.assertEqual(
            t("karta.wspolne.limit_krokow", "en", liczba=5),
            "  Step limit: 5  ")
        self.assertIn("Latarnia", t(
            "karta.podglad.brak_sceny", "pl", id="Latarnia"))


class TestZgodnoscKotlin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = "\n".join(p.read_text(encoding="utf-8") for p in sorted(KT_DIR.glob("*.kt")))
        cls.kt = kotlin_strings()

    def test_strings_1_do_1_z_katalogiem(self):
        self.assertEqual(self.kt["pl"], STRINGS["pl"])
        self.assertEqual(self.kt["en"], STRINGS["en"])

    def test_kazdy_uzyty_klucz_istnieje(self):
        used = set(re.findall(r'tr\(language, "([a-z0-9_.]+)"', self.src))
        used |= set(re.findall(r'cardGroup\(language, "([a-z0-9_.]+)"',
                               self.src))
        used |= set(re.findall(r'"(modul\.[a-z]+)"', self.src))
        self.assertTrue(used)
        for key in sorted(used):
            self.assertIn(key, STRINGS["pl"], key)

    def test_kazdy_klucz_karty_i_modulu_uzyty(self):
        for key in STRINGS["pl"]:
            if key.startswith(("karta.", "modul.")):
                # 2 wpisy w Strings (pl+en) + co najmniej 1 uzycie
                occurrences = self.src.count(f'"{key}"')
                self.assertGreaterEqual(occurrences, 3, key)

    def test_wszystkie_karty_biora_jezyk(self):
        for card in ("ChatCard", "AgentsRuntimeCard", "BrowserAgentCard",
                     "WorkflowCard", "GameBuilderScreen", "AppBuilderCard",
                     "FotoCard", "WideoCard", "GlosCard", "ModeleCard",
                     "IntegracjaCard", "PrywatnoscCard", "WydajnoscCard",
                     "WydanieCard", "WizardCard", "PreviewCard",
                     "AgentsCard"):
            self.assertRegex(self.src, r"fun " + card + r"\(\s*language: String", card)
            self.assertIn(f"{card}(language", self.src, card)

    def test_brak_twardych_tekstow_ui(self):
        # Poza blokiem Strings nie ma polskich zdan UI w Text("...").
        rest = self.src
        a = rest.index("internal object Strings {")
        b = rest.index("\n}\n", a)
        rest = rest[:a] + rest[b:]
        rest = re.sub(r"//.*", "", rest)
        forbidden = ("Zgoda na", "Limit krokow:", "Kreator Gier",
                     "Podglad gry", "Wyslij", "Od nowa", "Zakonczenie",
                     "Budzet assetow", "Ekrany:", "Sceny:", "Wiadomosc",
                     "Projekty (JSON", "Integracja 235 repozytoriow\"",
                     "if (en)", "labelPl", "A11yOutlinedA11yButton")
        for phrase in forbidden:
            self.assertNotIn(phrase, rest, phrase)


if __name__ == "__main__":
    unittest.main()
