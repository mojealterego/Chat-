"""Pulpit dnia: agregacja zrodel + ekran Androida jako 1. modul."""
import pathlib
import sys
import tempfile
import unittest
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from chatcore.calendar_local import Calendar
from chatcore.dashboard import (DEFAULT_GATES, dashboard_hash,
                                day_dashboard)
from chatcore.i18n import STRINGS, validate_catalog
from chatcore.notes import NoteBook
from chatcore.project_store import ProjectStore
from chatcore.tasks import TaskList

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
      "/chatplus/gamebuilder")
NOW = datetime(2027, 1, 5, 12, 0)


def make():
    tasks = TaskList()
    tasks.add("Zalegle", due="2027-01-04T09:00", priority="high")
    tasks.add("Dzis wazne", due="2027-01-05T18:00",
              priority="high")
    tasks.add("Jutro", due="2027-01-06T09:00")
    tasks.add("Bez terminu")
    done = tasks.add("Zrobione", due="2027-01-05T08:00")
    tasks.complete(done.id, now=NOW)
    cal = Calendar()
    cal.add("Wystawa", "2027-01-05T18:00", "2027-01-05T20:00",
            location="Zamek Cieszyn")
    cal.add("Spotkanie", "2027-01-05T19:00", "2027-01-05T21:00")
    cal.add("Jutrzejsze", "2027-01-06T09:00")
    notes = NoteBook()
    notes.add("Przypieta", "tresc", tags=["foto"], pinned=True)
    notes.add("Zwykla", "inna", tags=["foto", "dom"])
    return tasks, cal, notes


class TestDashboardLogic(unittest.TestCase):
    def test_zadania_grupy_i_liczniki(self):
        tasks, cal, notes = make()
        out = day_dashboard(NOW, tasks, cal, notes)
        self.assertEqual(out["date"], "2027-01-05")
        self.assertEqual(out["tasks"]["counts"], {
            "overdue": 1, "today": 1, "upcoming": 1,
            "no_due": 1, "done": 1})
        self.assertEqual(out["tasks"]["overdue"][0]["title"],
                         "Zalegle")

    def test_kalendarz_konflikty_i_wolne_okna(self):
        tasks, cal, notes = make()
        out = day_dashboard(NOW, tasks, cal, notes)
        self.assertEqual(out["calendar"]["today_count"], 2)
        self.assertEqual(out["calendar"]["tomorrow_count"], 1)
        self.assertEqual(out["calendar"]["conflicts"], 1)
        self.assertTrue(out["calendar"]["free_slots"])

    def test_notatki_przypiete_i_tagi(self):
        tasks, cal, notes = make()
        out = day_dashboard(NOW, tasks, cal, notes)
        self.assertEqual(out["notes"]["count"], 2)
        self.assertEqual(out["notes"]["pinned_count"], 1)
        self.assertEqual(out["notes"]["pinned"][0]["title"],
                         "Przypieta")
        self.assertEqual(out["notes"]["tags"][0],
                         {"tag": "foto", "count": 2})

    def test_projekty_game_app(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProjectStore(tmp)
            store.save("game", '{"ir_version":"1.0","project":'
                               '{"title":"Latarnia",'
                               '"archetype":"narrative"}}')
            store.save("app", '{"ir_version":"1.0","project":'
                              '{"title":"Galeria",'
                              '"archetype":"gallery"}}')
            metas = store.list("game") + store.list("app")
        out = day_dashboard(NOW, projects=metas)
        self.assertEqual(out["projects"]["game_count"], 1)
        self.assertEqual(out["projects"]["app_count"], 1)
        self.assertEqual(out["projects"]["game"][0]["title"],
                         "Latarnia")

    def test_bramki_domyslne_i_nadpisane(self):
        out = day_dashboard(NOW)
        self.assertEqual(out["gates"]["total"], 10)
        self.assertEqual(out["gates"]["passed"], 6)
        self.assertEqual(out["gates"]["waiting"], 4)
        self.assertEqual(out["gates"]["failed"], 0)
        self.assertEqual(len(DEFAULT_GATES), 10)
        bad = day_dashboard(NOW, gates=[
            {"id": "testy", "status": "failed"}])
        self.assertEqual(bad["attention"][0]["kind"], "gate_failed")
        with self.assertRaises(ValueError):
            day_dashboard(NOW, gates=[
                {"id": "x", "status": "zielona"}])

    def test_uwaga_kolejnosc(self):
        tasks, cal, notes = make()
        out = day_dashboard(NOW, tasks, cal, notes)
        kinds = [a["kind"] for a in out["attention"]]
        self.assertEqual(kinds, ["task_overdue", "event_conflict",
                                 "task_today_high"])

    def test_puste_zrodla_i_limit(self):
        out = day_dashboard(NOW)
        self.assertEqual(out["tasks"]["counts"]["overdue"], 0)
        self.assertEqual(out["calendar"]["today"], [])
        self.assertEqual(out["notes"]["count"], 0)
        self.assertEqual(out["attention"], [])
        tasks, cal, notes = make()
        limited = day_dashboard(NOW, tasks, cal, notes, limit=1)
        self.assertEqual(len(limited["calendar"]["today"]), 1)
        self.assertEqual(limited["calendar"]["today_count"], 2)

    def test_sekrety_maskowane_i_hash(self):
        out = day_dashboard(NOW, projects=[
            {"kind": "game", "id": "x",
             "title": "token: abc", "archetype": "", "size": 1}])
        self.assertEqual(out["projects"]["game"][0]["title"],
                         "[ukryte]")
        self.assertEqual(out["state_hash"], dashboard_hash(out))
        again = day_dashboard(datetime(2027, 1, 5, 13, 0),
                              projects=[
                                  {"kind": "game", "id": "x",
                                   "title": "token: abc",
                                   "archetype": "", "size": 1}])
        self.assertEqual(again["state_hash"], out["state_hash"])

    def test_i18n_i_audyt_ui_pierwszy_modul(self):
        self.assertEqual(validate_catalog(), [])
        self.assertEqual(len(STRINGS["pl"]), 344)
        self.assertEqual(len(STRINGS["en"]), 344)
        main = (KT / "MainActivity.kt").read_text()
        self.assertLess(main.index('PULPIT("modul.pulpit")'),
                        main.index('CZAT("modul.czat")'))
        self.assertIn("mutableStateOf(ChatModule.PULPIT)", main)
        self.assertIn("DashboardCard(language, store)", main)
        card = (KT / "DashboardCard.kt").read_text()
        for needle in ("store.tasks", "store.notes",
                       "store.events", "FileProjectStore",
                       "karta.pulpit.bramki",
                       "conflictingEventIds"):
            self.assertIn(needle, card)
        strings = (KT / "Strings.kt").read_text()
        for key in STRINGS["pl"]:
            if key.startswith(("modul.pulpit", "karta.pulpit")):
                self.assertIn(f'"{key}"', strings)


if __name__ == "__main__":
    unittest.main()
