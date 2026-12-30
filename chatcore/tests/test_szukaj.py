"""Wyszukiwanie w projektach i czacie: logika + audyt statyczny UI."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from chatcore.i18n import STRINGS, validate_catalog
from chatcore.search_index import (SearchIndex, build_index, normalize,
                                   tokenize)

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
      "/chatplus/gamebuilder")

GAME = {"ir_version": "1.0",
        "project": {"title": "Latarnia nad Wisłą", "archetype": "noir"},
        "scenes": [{"id": "start", "title": "Przystań",
                    "text": "Mgła nad rzeką, latarnia gaśnie."},
                   {"id": "fin", "title": "Światło",
                    "text": "Latarnia świeci znowu."}]}
APP = {"ir_version": "1.0",
       "project": {"title": "Galeria zdjęć", "archetype": "galeria-foto"},
       "screens": [{"id": "lista", "title": "Zdjęcia",
                    "text": "Miniaturki fotografii z Cieszyna."}]}
CHAT = [{"role": "user", "text": "Jak sfotografować latarnię nocą?"},
        {"role": "assistant", "text": "Statyw i długi czas naświetlania."},
        {"role": "system", "text": "sekretny prompt"}]


def make_index():
    return build_index([("game", "latarnia", GAME),
                        ("app", "galeria", APP)], CHAT)


class TestSearchLogic(unittest.TestCase):
    def test_normalizacja_pl(self):
        self.assertEqual(normalize("Wisłą Łódź"), "wisla lodz")
        self.assertEqual(tokenize("Mgła, rzeką!"), ["mgla", "rzeka"])

    def test_szukaj_bez_znakow_diakrytycznych(self):
        hits = make_index().search("latarnia")
        self.assertTrue(hits)
        self.assertEqual(hits[0]["source"], "game")
        self.assertEqual(hits[0]["id"], "latarnia")

    def test_and_prefiks_i_filtr_zrodla(self):
        index = make_index()
        self.assertEqual(index.search("latarnia galeria"), [])
        self.assertTrue(index.search("latar"))
        chat = index.search("statyw", source="chat")
        self.assertEqual(len(chat), 1)
        self.assertEqual(index.search("statyw", source="game"), [])
        with self.assertRaises(ValueError):
            index.search("x", source="web")

    def test_puste_zapytanie_limit_projekcja(self):
        index = make_index()
        self.assertEqual(index.search(""), [])
        self.assertEqual(index.search("latarnia", limit=0), [])
        rows = index.search("latarnia", limit=1,
                            fields=("source", "id"))
        self.assertEqual(rows, [{"source": "game", "id": "latarnia"}])

    def test_czat_pomija_role_system(self):
        self.assertEqual(make_index().search("sekretny"), [])

    def test_sekrety_nie_wchodza_do_indeksu(self):
        doc = {"project": {"title": "X"},
               "scenes": [{"id": "a", "text": "widoczne",
                           "api_key": "tajnyklucz"}]}
        index = build_index([("game", "x", doc)], [])
        self.assertEqual(index.search("tajnyklucz"), [])
        self.assertTrue(index.search("widoczne"))

    def test_usuwanie_i_aktualizacja(self):
        index = make_index()
        before = index.state_hash()
        self.assertTrue(index.remove("app", "galeria"))
        self.assertFalse(index.remove("app", "galeria"))
        self.assertEqual(index.search("galeria"), [])
        self.assertNotEqual(before, index.state_hash())
        index.add({"source": "app", "id": "galeria",
                   "title": "Nowa galeria", "archetype": "",
                   "text": "portrety"})
        self.assertTrue(index.search("portrety"))
        self.assertEqual(len(index), 4)  # game + app + 2 czatu


class TestSearchUi(unittest.TestCase):
    def test_klucze_i18n_spojne(self):
        self.assertEqual(validate_catalog(), [])
        for lang in ("pl", "en"):
            self.assertIn("modul.szukaj", STRINGS[lang])
            self.assertIn("karta.szukaj.tytul", STRINGS[lang])

    def test_ekran_szukaj_w_nawigacji_i_strings(self):
        main = (KT / "MainActivity.kt").read_text()
        card = (KT / "SearchCard.kt").read_text()
        strings = (KT / "Strings.kt").read_text()
        self.assertIn('SZUKAJ("modul.szukaj")', main)
        self.assertIn("SearchCard(language, chatHistory)", main)
        self.assertIn("LocalSearchIndex", card)
        self.assertIn("FileProjectStore", card)
        self.assertIn('"karta.szukaj.tytul"', strings)
        self.assertIn('"modul.szukaj"', strings)
        # surowe Button tylko w wrapperach dostepnosci
        self.assertNotIn("Button(", card.replace("A11yButton(", "")
                         .replace("A11yOutlinedButton(", ""))


if __name__ == "__main__":
    unittest.main()
