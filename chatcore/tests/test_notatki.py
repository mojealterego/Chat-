"""Notatki lokalne: tagi, wyszukiwanie, przypinanie + audyt UI."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from chatcore.i18n import STRINGS, validate_catalog
from chatcore.notes import NoteBook, fold, normalize_tags

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
      "/chatplus/gamebuilder")


def make():
    book = NoteBook()
    book.add("Zdjęcia z Cieszyna", "Wystawa w zamku, światło wieczorne",
             tags="#Foto, Cieszyn foto")
    book.add("Pomysł na grę", "Latarnia i mgła nad przystanią",
             tags=["gra", "narracja"])
    book.add("Zakupy", "Karta pamięci i baterie", tags="foto, sprzet")
    return book


class TestNotesLogic(unittest.TestCase):
    def test_tagi_normalizacja(self):
        self.assertEqual(normalize_tags("#Foto, Cieszyn foto"),
                         ["foto", "cieszyn"])
        self.assertEqual(normalize_tags(["Łódź", "a b", ""]),
                         ["lodz", "a-b"])
        book = make()
        self.assertEqual(book.tags()[0], {"tag": "foto", "count": 2})

    def test_wyszukiwanie_bez_diakrytykow(self):
        book = make()
        hits = book.search("zdjecia swiatlo")
        self.assertEqual([h["title"] for h in hits],
                         ["Zdjęcia z Cieszyna"])
        self.assertEqual(fold("Łódź ŻŹ"), "lodz zz")

    def test_prefiks_and_i_filtr_tagu(self):
        book = make()
        self.assertEqual(len(book.search("fot")), 2)
        self.assertEqual(
            [h["title"] for h in book.search("", tag="#foto")],
            ["Zdjęcia z Cieszyna", "Zakupy"])
        self.assertEqual(book.search("foto gra"), [])

    def test_ranking_tytul_przed_trescia(self):
        book = NoteBook()
        book.add("Inna", "latarnia w tresci")
        book.add("Latarnia", "opis")
        self.assertEqual(book.search("latarnia")[0]["title"],
                         "Latarnia")

    def test_przypinanie_i_lista(self):
        book = make()
        note = book.list()[-1]
        book.set_pinned(note["id"], True)
        self.assertEqual(book.list()[0]["id"], note["id"])
        self.assertTrue(book.list()[0]["pinned"])

    def test_edycja_i_usuwanie_z_potwierdzeniem(self):
        book = make()
        note = book.add("Robocza", "szkic", tags=["x"])
        book.edit(note.id, title="Gotowa", tags="y, z")
        edited = book.search("gotowa")[0]
        self.assertEqual(edited["tags"], ["y", "z"])
        with self.assertRaises(PermissionError):
            book.delete(note.id)
        self.assertTrue(book.delete(note.id, confirm="USUN"))
        self.assertEqual(book.search("gotowa"), [])

    def test_sekrety_i_walidacja(self):
        book = NoteBook()
        with self.assertRaises(ValueError):
            book.add("token: abc")
        with self.assertRaises(ValueError):
            book.add("Ok", "password=abc")
        with self.assertRaises(ValueError):
            book.add("  ")
        with self.assertRaises(ValueError):
            book.add("Ok", tags=[f"t{i}" for i in range(21)])

    def test_eksport_import_hash(self):
        book = make()
        clone = NoteBook.import_(book.export())
        self.assertEqual(clone.state_hash(), book.state_hash())
        with self.assertRaises(ValueError):
            NoteBook.import_({"version": 2, "notes": []})
        bad = book.export()
        bad["notes"][0]["body"] = "secret: x"
        with self.assertRaises(ValueError):
            NoteBook.import_(bad)

    def test_i18n_i_audyt_ui(self):
        self.assertEqual(validate_catalog(), [])
        self.assertEqual(len(STRINGS["pl"]), 344)
        self.assertEqual(len(STRINGS["en"]), 344)
        for key in ("modul.notatki", "a11y.notatki",
                    "karta.notatki.tytul", "karta.notatki.dodaj",
                    "karta.notatki.szukaj_pole",
                    "karta.notatki.stopka"):
            self.assertIn(key, STRINGS["pl"])
            self.assertIn(key, STRINGS["en"])
        card = (KT / "NotesCard.kt").read_text()
        main = (KT / "MainActivity.kt").read_text()
        store = (KT / "PersistentStore.kt").read_text()
        strings = (KT / "Strings.kt").read_text()
        self.assertIn("NotesCard", card)
        self.assertIn("noteMatches", card)
        self.assertIn("NOTATKI", main)
        self.assertIn("modul.notatki", main)
        self.assertIn("NoteStore", store)
        self.assertIn("notes_local", store)
        self.assertIn('"modul.notatki" to "Notatki"', strings)
        self.assertIn('"modul.notatki" to "Notes"', strings)
        self.assertNotIn("Button(", card.replace(
            "A11yButton(", "").replace("A11yOutlinedButton(", ""))


if __name__ == "__main__":
    unittest.main()
