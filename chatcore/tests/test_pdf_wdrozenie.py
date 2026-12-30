import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from chatcore.cloud_adapter import CloudAdapter, CloudBlocked, mock_transport
from chatcore.project_query import (parse_selector, project_summary,
                                    query_project, run_selector)
from chatcore.transactions import ProjectJournal, state_hash

GAME = {"ir_version": "1.0", "project": {"title": "Latarnia"},
        "scenes": [{"id": "s1", "type": "dialogue", "title": "Start",
                    "text": "x" * 500},
                   {"id": "s2", "type": "ending", "title": "Koniec"}],
        "assets": [{"id": "a1", "type": "image"}]}


class TransactionsTest(unittest.TestCase):
    def test_undo_redo_hash(self):
        journal = ProjectJournal(GAME)
        changed = copy.deepcopy(GAME)
        changed["project"]["title"] = "Latarnia 2"
        journal.apply("tytul", changed, actor="agent:narracja")
        self.assertNotEqual(journal.hash, state_hash(GAME))
        self.assertEqual(journal.undo()["project"]["title"], "Latarnia")
        self.assertEqual(journal.redo()["project"]["title"], "Latarnia 2")
        self.assertTrue(journal.verify())

    def test_new_apply_clears_redo_and_empty_undo(self):
        journal = ProjectJournal(GAME, kind="app")
        self.assertIsNone(journal.undo())
        journal.apply("a", dict(GAME, x=1))
        journal.undo()
        journal.apply("b", dict(GAME, x=2))
        self.assertIsNone(journal.redo())

    def test_export_import_and_tamper(self):
        journal = ProjectJournal(GAME)
        journal.apply("a", dict(GAME, x=1))
        restored = ProjectJournal.import_(journal.export())
        self.assertEqual(restored.hash, journal.hash)
        data = journal.export()
        data["entries"][1]["label"] = "podmienione"
        with self.assertRaises(ValueError):
            ProjectJournal.import_(data)


class QueryTest(unittest.TestCase):
    def test_summary_and_projection(self):
        self.assertEqual(project_summary(GAME)["counts"]["scenes"], 2)
        result = query_project(GAME, "scenes", type_="dialogue",
                               fields=["id", "title"])
        self.assertEqual(result["items"],
                         [{"id": "s1", "title": "Start"}])

    def test_selector_contains_limit(self):
        result = run_selector(GAME, "scenes[contains=koniec].id")
        self.assertEqual(result["items"], [{"id": "s2"}])
        self.assertEqual(parse_selector("assets")["collection"], "assets")
        with self.assertRaises(ValueError):
            query_project(GAME, "nie_ma")


class CloudTest(unittest.TestCase):
    def make(self, **kw):
        kw.setdefault("transport", mock_transport)
        kw.setdefault("key_resolver", lambda: "test-key")
        kw.setdefault("enabled", True)
        return CloudAdapter(**kw)

    def test_disabled_by_default(self):
        with self.assertRaises(CloudBlocked):
            CloudAdapter().complete("hej")

    def test_confirm_over_usd_and_budget(self):
        adapter = self.make(budget_usd=0.20)
        with self.assertRaises(CloudBlocked):
            adapter.complete("hej", estimated_cost_usd=0.15)
        adapter.complete("hej", estimated_cost_usd=0.15, confirmed=True)
        with self.assertRaises(CloudBlocked):
            adapter.complete("inny", estimated_cost_usd=0.15,
                             confirmed=True)

    def test_cache_and_no_key(self):
        adapter = self.make()
        first = adapter.complete("hej", estimated_cost_usd=0.01)
        second = adapter.complete("hej", estimated_cost_usd=0.01)
        self.assertFalse(first["cached"])
        self.assertTrue(second["cached"])
        self.assertEqual(second["cost_usd"], 0.0)
        with self.assertRaises(CloudBlocked):
            self.make(key_resolver=lambda: None).complete("hej")

    def test_circuit_breaker(self):
        def broken(prompt, key, model):
            raise RuntimeError("down")
        adapter = self.make(transport=broken, max_retries=0,
                            breaker_threshold=2)
        for _ in range(2):
            with self.assertRaises(CloudBlocked):
                adapter.complete("hej")
        self.assertTrue(adapter.breaker_open)
        with self.assertRaises(CloudBlocked):
            adapter.complete("hej")


if __name__ == "__main__":
    unittest.main()
