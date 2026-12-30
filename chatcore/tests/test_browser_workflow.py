#!/usr/bin/env python3
"""Testy wlasnego agenta przegladarki i silnika workflow."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from chatcore.browser_agent import (BrowserAgent, BrowserLimits,
                                    demo_browser, validate_plan)
from chatcore.workflow import WorkflowEngine, validate_workflow


class BrowserAgentTest(unittest.TestCase):
    def test_plan_extract(self):
        agent = BrowserAgent(demo_browser())
        run = agent.run([
            {"action": "goto", "url": "mock://start"},
            {"action": "click", "selector": "#cennik"},
            {"action": "extract", "selector": "#cena"},
        ])
        self.assertTrue(run.ok, run.blocked)
        self.assertEqual(run.extracted, ["0 zl"])
        self.assertEqual(len(run.steps), 3)

    def test_pay_bez_zgody_fail_closed(self):
        browser = demo_browser()
        agent = BrowserAgent(browser)  # brak confirm
        run = agent.run([
            {"action": "goto", "url": "mock://cennik"},
            {"action": "pay", "selector": "#kup", "amount_usd": 5},
        ])
        self.assertFalse(run.ok)
        self.assertIn("zgody czlowieka", run.blocked)
        self.assertEqual(browser.submitted, [])  # nic nie wykonano

    def test_submit_ze_zgoda(self):
        browser = demo_browser()
        agent = BrowserAgent(browser, confirm=lambda step: True)
        run = agent.run([
            {"action": "goto", "url": "mock://start"},
            {"action": "type", "selector": "#szukaj", "text": "latarnia"},
            {"action": "submit", "selector": "#szukaj"},
        ])
        self.assertTrue(run.ok, run.blocked)
        self.assertEqual(browser.submitted[0][2], {"#szukaj": "latarnia"})

    def test_limit_krokow_i_kosztu(self):
        agent = BrowserAgent(demo_browser(),
                             limits=BrowserLimits(max_steps=1))
        run = agent.run([{"action": "goto", "url": "mock://start"},
                         {"action": "extract"}])
        self.assertFalse(run.ok)
        self.assertIn("limit krokow", run.blocked)
        agent = BrowserAgent(demo_browser(), confirm=lambda s: True,
                             limits=BrowserLimits(max_cost_usd=1.0))
        run = agent.run([
            {"action": "goto", "url": "mock://cennik"},
            {"action": "pay", "selector": "#kup", "amount_usd": 5},
        ])
        self.assertFalse(run.ok)
        self.assertIn("limit", run.blocked)

    def test_domena_poza_allowlista(self):
        agent = BrowserAgent(demo_browser())
        run = agent.run([{"action": "goto", "url": "https://example.com/"}])
        self.assertFalse(run.ok)
        self.assertIn("allowlista", run.blocked)

    def test_walidacja_planu(self):
        self.assertTrue(validate_plan([]))
        self.assertTrue(validate_plan([{"action": "skacz"}]))
        self.assertTrue(validate_plan([{"action": "goto"}]))
        self.assertEqual(validate_plan(
            [{"action": "goto", "url": "mock://start"}]), [])


class WorkflowTest(unittest.TestCase):
    def _engine(self):
        engine = WorkflowEngine()
        engine.register("pobierz", lambda ctx: {"cena": 0})
        engine.register("raport", lambda ctx: {"raport": "gotowy"})
        engine.register("alarm", lambda ctx: {"raport": "alarm"})
        return engine

    def _nodes(self):
        return [
            {"id": "start", "kind": "task", "handler": "pobierz",
             "next": "warunek"},
            {"id": "warunek", "kind": "condition", "expr": "cena == 0",
             "on_true": "ok", "on_false": "zle"},
            {"id": "ok", "kind": "task", "handler": "raport", "next": None},
            {"id": "zle", "kind": "task", "handler": "alarm", "next": None},
        ]

    def test_przebieg_z_warunkiem(self):
        run = self._engine().run(self._nodes(), "start")
        self.assertTrue(run.ok, run.blocked)
        self.assertEqual(run.vars["raport"], "gotowy")
        self.assertEqual([j["node"] for j in run.journal],
                         ["start", "warunek", "ok"])

    def test_retry_az_do_sukcesu(self):
        calls = {"n": 0}

        def flaky(ctx):
            calls["n"] += 1
            if calls["n"] < 3:
                raise RuntimeError("chwilowy blad")
            return {"wynik": "ok"}

        engine = WorkflowEngine({"flaky": flaky})
        run = engine.run([{"id": "a", "kind": "task", "handler": "flaky",
                           "retries": 2, "next": None}], "a")
        self.assertTrue(run.ok, run.blocked)
        self.assertEqual(calls["n"], 3)
        self.assertEqual(len(run.journal), 3)

    def test_retry_wyczerpany_blokuje(self):
        engine = WorkflowEngine(
            {"padaj": lambda ctx: (_ for _ in ()).throw(ValueError("zle"))})
        run = engine.run([{"id": "a", "kind": "task", "handler": "padaj",
                           "retries": 1, "next": None}], "a")
        self.assertFalse(run.ok)
        self.assertIn("po 2 probach", run.blocked)

    def test_brak_handlera_fail_closed(self):
        run = WorkflowEngine().run(
            [{"id": "a", "kind": "task", "handler": "nie_ma",
              "next": None}], "a")
        self.assertFalse(run.ok)
        self.assertIn("fail-closed", run.blocked)

    def test_petla_limit_krokow(self):
        engine = WorkflowEngine({"x": lambda ctx: {}}, max_steps=5)
        run = engine.run([{"id": "a", "kind": "task", "handler": "x",
                           "next": "a"}], "a")
        self.assertFalse(run.ok)
        self.assertIn("limit krokow", run.blocked)

    def test_warunek_bezpieczny(self):
        engine = WorkflowEngine()
        run = engine.run(
            [{"id": "w", "kind": "condition",
              "expr": "__import__('os')", "on_true": None,
              "on_false": None}], "w")
        self.assertFalse(run.ok)
        run = engine.run(
            [{"id": "w", "kind": "condition", "expr": "brak > 1",
              "on_true": None, "on_false": None}], "w")
        self.assertFalse(run.ok)
        self.assertIn("nieznana zmienna", run.blocked)

    def test_walidacja_grafu(self):
        self.assertTrue(validate_workflow([], "a"))
        self.assertTrue(validate_workflow(
            [{"id": "a", "kind": "task", "handler": "x", "next": "b"}], "a"))
        self.assertEqual(validate_workflow(self._nodes(), "start"), [])


if __name__ == "__main__":
    unittest.main()
