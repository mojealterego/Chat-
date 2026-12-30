"""Zadania i przypomnienia: terminy, priorytety, powtarzalnosc,
plan powiadomien + audyt UI."""
import pathlib
import sys
import unittest
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from chatcore.i18n import STRINGS, validate_catalog
from chatcore.tasks import NOTIFICATION_CONTRACT, TaskList

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
      "/chatplus/gamebuilder")
NOW = datetime(2026, 12, 30, 12, 0)


def make():
    tasks = TaskList()
    tasks.add("Zalegle zdjecia", due="2026-12-29T09:00",
              priority="high")
    tasks.add("Dzis wystawa", due="2026-12-30T18:00")
    tasks.add("Jutro repo", due="2026-12-31")
    tasks.add("Bez terminu")
    return tasks


class TestTasksLogic(unittest.TestCase):
    def test_sortowanie_i_grupy(self):
        tasks = make()
        titles = [t["title"] for t in tasks.list(NOW)]
        self.assertEqual(titles, ["Zalegle zdjecia", "Dzis wystawa",
                                  "Jutro repo", "Bez terminu"])
        buckets = tasks.buckets(NOW)
        self.assertEqual(len(buckets["overdue"]), 1)
        self.assertEqual(len(buckets["today"]), 1)
        self.assertEqual(len(buckets["upcoming"]), 1)
        self.assertEqual(len(buckets["no_due"]), 1)
        self.assertEqual(tasks.list(NOW)[2]["due"],
                         "2026-12-31T09:00")

    def test_walidacja_i_sekrety(self):
        tasks = TaskList()
        for kwargs in ({"title": ""}, {"title": "x" * 201},
                       {"title": "api_key: abc"},
                       {"title": "ok", "priority": "pilne"},
                       {"title": "ok", "recurrence": "rocznie"},
                       {"title": "ok", "due": "jutro"},
                       {"title": "ok", "remind_minutes": -1}):
            with self.assertRaises(ValueError):
                tasks.add(**kwargs)

    def test_ukonczenie_cofniecie_usuwanie(self):
        tasks = make()
        task_id = tasks.list(NOW)[0]["id"]
        self.assertIsNone(tasks.complete(task_id, NOW))
        self.assertEqual(len(tasks.buckets(NOW)["done"]), 1)
        tasks.reopen(task_id)
        self.assertEqual(len(tasks.buckets(NOW)["overdue"]), 1)
        with self.assertRaises(PermissionError):
            tasks.delete(task_id)
        self.assertTrue(tasks.delete(task_id, confirm="USUN"))
        self.assertFalse(tasks.delete(task_id, confirm="USUN"))

    def test_powtarzalnosc(self):
        tasks = TaskList()
        daily = tasks.add("Codzienny przeglad",
                          due="2026-12-30T09:00", recurrence="daily")
        nxt = tasks.complete(daily.id, NOW)
        self.assertEqual(nxt.due, "2026-12-31T09:00")
        monthly = tasks.add("Miesieczny raport",
                            due="2026-01-31T09:00",
                            recurrence="monthly")
        nxt = tasks.complete(monthly.id, NOW)
        self.assertEqual(nxt.due, "2026-02-28T09:00")

    def test_plan_powiadomien(self):
        tasks = make()
        plan = tasks.reminder_plan(NOW)
        self.assertEqual(len(plan), 3)
        self.assertTrue(plan[0]["immediate"])
        self.assertEqual(plan[0]["channel_id"], "chatplus_tasks")
        self.assertEqual(
            NOTIFICATION_CONTRACT["permission"],
            "android.permission.POST_NOTIFICATIONS")
        done = tasks.list(NOW)[1]["id"]
        tasks.complete(done, NOW)
        self.assertEqual(len(tasks.reminder_plan(NOW)), 2)

    def test_eksport_import_hash(self):
        tasks = make()
        restored = TaskList.import_(tasks.export())
        self.assertEqual(restored.state_hash(), tasks.state_hash())
        with self.assertRaises(ValueError):
            TaskList.import_({"version": 2, "tasks": []})


class TestTasksUi(unittest.TestCase):
    def test_klucze_i18n_spojne(self):
        self.assertEqual(validate_catalog(), [])
        for lang in ("pl", "en"):
            self.assertIn("modul.zadania", STRINGS[lang])
            self.assertIn("karta.zadania.tytul", STRINGS[lang])
            self.assertIn("karta.zadania.powiadomienia",
                          STRINGS[lang])

    def test_ekran_zadania_w_nawigacji_i_strings(self):
        main = (KT / "MainActivity.kt").read_text()
        card = (KT / "TasksCard.kt").read_text()
        strings = (KT / "Strings.kt").read_text()
        self.assertIn('ZADANIA("modul.zadania")', main)
        self.assertIn("TasksCard(language, store)", main)
        self.assertIn("chatplus_tasks", card)
        self.assertIn("POST_NOTIFICATIONS", card)
        self.assertIn('deleteTask(task.id, "USUN")', card)
        self.assertIn('"karta.zadania.tytul"', strings)
        self.assertIn('"modul.zadania"', strings)
        self.assertNotIn("Button(", card.replace("A11yButton(", "")
                         .replace("A11yOutlinedButton(", ""))

    def test_magazyn_zadan_fail_closed(self):
        store = (KT / "PersistentStore.kt").read_text()
        self.assertIn("interface TaskStore", store)
        self.assertIn("tasks_local", store)
        self.assertIn("SECRET_PATTERN", store)
        self.assertIn('confirm != "USUN"', store)


if __name__ == "__main__":
    unittest.main()
