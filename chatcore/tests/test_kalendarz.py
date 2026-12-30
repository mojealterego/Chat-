"""Kalendarz lokalny: wydarzenia, powtarzalnosc, konflikty + UI."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from chatcore.calendar_local import Calendar
from chatcore.i18n import STRINGS, validate_catalog

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
      "/chatplus/gamebuilder")


def make():
    cal = Calendar()
    cal.add("Wystawa", "2027-01-05T18:00", "2027-01-05T20:00",
            location="Zamek Cieszyn")
    cal.add("Trening", "2027-01-04T09:00", "2027-01-04T10:00",
            recurrence="weekly", count=4)
    cal.add("Urodziny", "2027-01-10", all_day=True,
            recurrence="yearly")
    return cal


class TestCalendarLogic(unittest.TestCase):
    def test_dodawanie_i_dzien(self):
        cal = make()
        day = cal.day("2027-01-05")
        self.assertEqual([o["title"] for o in day], ["Wystawa"])
        self.assertEqual(day[0]["location"], "Zamek Cieszyn")
        cal.add("Krotkie", "2027-01-05T12:00")
        occ = cal.day("2027-01-05")
        self.assertEqual(occ[0]["end"], "2027-01-05T13:00")

    def test_powtarzalnosc_count_i_until(self):
        cal = make()
        occ = cal.occurrences("2027-01-01", "2027-03-01")
        trening = [o for o in occ if o["title"] == "Trening"]
        self.assertEqual(len(trening), 4)
        self.assertEqual(trening[-1]["start"], "2027-01-25T09:00")
        cal2 = Calendar()
        cal2.add("Codziennie", "2027-01-01T08:00",
                 recurrence="daily", until="2027-01-03T08:00")
        self.assertEqual(
            len(cal2.occurrences("2027-01-01", "2027-02-01")), 3)

    def test_miesieczna_koniec_miesiaca(self):
        cal = Calendar()
        cal.add("Rachunek", "2027-01-31T09:00",
                recurrence="monthly", count=3)
        starts = [o["start"] for o in
                  cal.occurrences("2027-01-01", "2027-05-01")]
        self.assertEqual(starts, ["2027-01-31T09:00",
                                  "2027-02-28T09:00",
                                  "2027-03-31T09:00"])

    def test_konflikty(self):
        cal = make()
        cal.add("Spotkanie", "2027-01-11T09:30", "2027-01-11T10:30")
        pairs = cal.conflicts("2027-01-01", "2027-02-01")
        self.assertEqual(len(pairs), 1)
        self.assertEqual({pairs[0]["a"]["title"],
                          pairs[0]["b"]["title"]},
                         {"Trening", "Spotkanie"})
        # stykajace sie (koniec = poczatek) to nie konflikt
        cal.add("Po treningu", "2027-01-18T10:00",
                "2027-01-18T11:00")
        self.assertEqual(
            len(cal.conflicts("2027-01-01", "2027-02-01")), 1)

    def test_wolne_okna(self):
        cal = Calendar()
        cal.add("Rano", "2027-01-05T09:00", "2027-01-05T10:00")
        cal.add("Poludnie", "2027-01-05T12:00", "2027-01-05T13:00")
        slots = cal.free_slots("2027-01-05", min_minutes=60)
        self.assertEqual([(s["start"][11:], s["end"][11:])
                          for s in slots],
                         [("08:00", "09:00"), ("10:00", "12:00"),
                          ("13:00", "20:00")])

    def test_calodniowe(self):
        cal = make()
        occ = cal.day("2027-01-10")
        self.assertEqual(len(occ), 1)
        self.assertTrue(occ[0]["all_day"])
        self.assertEqual(occ[0]["end"], "2027-01-11T00:00")
        yearly = cal.occurrences("2028-01-01", "2028-02-01")
        self.assertEqual([o["title"] for o in yearly], ["Urodziny"])

    def test_walidacja_i_sekrety(self):
        cal = Calendar()
        with self.assertRaises(ValueError):
            cal.add("token: abc", "2027-01-05T09:00")
        with self.assertRaises(ValueError):
            cal.add("Ok", "2027-01-05T10:00", "2027-01-05T09:00")
        with self.assertRaises(ValueError):
            cal.add("Ok", "2027-01-05T09:00", recurrence="hourly")
        with self.assertRaises(ValueError):
            cal.add("Ok", "2027-01-05T09:00", count=3)
        with self.assertRaises(ValueError):
            cal.add("  ", "2027-01-05T09:00")

    def test_usuwanie_eksport_import_hash(self):
        cal = make()
        event = cal.add("Robocze", "2027-01-06T09:00")
        with self.assertRaises(PermissionError):
            cal.delete(event.id)
        self.assertTrue(cal.delete(event.id, confirm="USUN"))
        clone = Calendar.import_(cal.export())
        self.assertEqual(clone.state_hash(), cal.state_hash())
        with self.assertRaises(ValueError):
            Calendar.import_({"version": 2, "events": []})
        bad = cal.export()
        bad["events"][0]["title"] = "secret: x"
        with self.assertRaises(ValueError):
            Calendar.import_(bad)

    def test_i18n_i_audyt_ui(self):
        self.assertEqual(validate_catalog(), [])
        self.assertEqual(len(STRINGS["pl"]), 303)
        self.assertEqual(len(STRINGS["en"]), 303)
        for key in ("modul.kalendarz", "a11y.kalendarz",
                    "karta.kalendarz.tytul", "karta.kalendarz.dodaj",
                    "karta.kalendarz.konflikt",
                    "karta.kalendarz.stopka"):
            self.assertIn(key, STRINGS["pl"])
            self.assertIn(key, STRINGS["en"])
        card = (KT / "CalendarCard.kt").read_text()
        main = (KT / "MainActivity.kt").read_text()
        store = (KT / "PersistentStore.kt").read_text()
        strings = (KT / "Strings.kt").read_text()
        self.assertIn("CalendarCard", card)
        self.assertIn("conflictingEventIds", card)
        self.assertIn("KALENDARZ", main)
        self.assertIn("modul.kalendarz", main)
        self.assertIn("EventStore", store)
        self.assertIn("calendar_local", store)
        self.assertIn('"modul.kalendarz" to "Kalendarz"', strings)
        self.assertIn('"modul.kalendarz" to "Calendar"', strings)
        self.assertNotIn("Button(", card.replace(
            "A11yButton(", "").replace("A11yOutlinedButton(", ""))


if __name__ == "__main__":
    unittest.main()
