"""Audyt statyczny trwalych projektow Game/App Buildera (Android).

Bez buildu APK: magazyn plikow JSON IR, zapis atomowy, lista,
wczytywanie fail-closed, usuwanie z potwierdzeniem, podpiecie
w kartach Game/App, teksty z katalogu PL/EN, brak sekretow.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/"
      "mojealterego/chatplus/gamebuilder")


def read(name):
    return (KT / name).read_text("utf-8")


class TestProjektyAndroid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = read("ProjectStore.kt")
        cls.card = read("ProjectsCard.kt")
        cls.game = read("GameBuilderCards.kt")
        cls.app = read("AppChatCards.kt")

    def test_kontrakt_i_magazyn_plikow(self):
        for sym in ("interface ProjectStore", "class FileProjectStore",
                    '"projects"', "filesDir", "fun list", "fun save",
                    "fun load", "fun delete"):
            self.assertIn(sym, self.store)

    def test_zapis_atomowy_i_limity(self):
        self.assertIn(".tmp", self.store)
        self.assertIn("renameTo", self.store)
        self.assertIn("MAX_PROJECTS = 100", self.store)
        self.assertIn("MAX_BYTES = 2_000_000", self.store)
        self.assertIn("SHA-256", self.store)

    def test_walidacja_i_sekrety(self):
        self.assertIn('optString("ir_version") == "1.0"', self.store)
        self.assertIn("checkNoSecrets", self.store)
        for word in ("password", "api_key"):
            self.assertIn(word, self.store)  # lista zakazanych kluczy
        self.assertIn("slugify", self.store)

    def test_usuwanie_tylko_z_potwierdzeniem(self):
        self.assertIn("require(confirmed)", self.store)
        self.assertIn("AlertDialog", self.card)
        self.assertIn("pendingDelete", self.card)
        self.assertIn("confirmed = true", self.card)
        self.assertIn("karta.projekty.usun_tytul", self.card)
        self.assertIn("karta.projekty.anuluj", self.card)

    def test_lista_wczytywanie_zapis_ui(self):
        for key in ("karta.projekty.tytul", "karta.projekty.zapisz",
                    "karta.projekty.pusty", "karta.projekty.pozycja",
                    "karta.projekty.wczytaj", "karta.projekty.usun",
                    "karta.projekty.zapisano", "karta.projekty.wczytano",
                    "karta.projekty.usunieto", "karta.projekty.blad"):
            self.assertIn(key, self.card)
        self.assertIn("store.list(kind)", self.card)
        self.assertIn("store.save(kind, currentJson)", self.card)
        self.assertIn("store.load(kind, meta.id)", self.card)

    def test_podpiecie_game_i_app(self):
        self.assertIn('ProjectsCard(language, "game", rawJson)', self.game)
        self.assertIn("key(rawJson)", self.game)
        self.assertIn('language, "app"', self.app)
        self.assertIn("loadedArchetype in archetypes", self.app)

    def test_importy_uzyte(self):
        for src in (self.store, self.card):
            imports = re.findall(r"^import\s+([\w.]+)$", src, re.M)
            body = re.sub(r"^import\s+[\w.]+$", "", src, flags=re.M)
            for imp in imports:
                sym = imp.split(".")[-1]
            if sym in ("getValue", "setValue"):
                continue  # delegat `by remember`
                if sym in ("getValue", "setValue"):
                    continue  # delegat `by remember`
                self.assertRegex(body, r"\b" + re.escape(sym) + r"\b", imp)


if __name__ == "__main__":
    unittest.main()
