import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents_runtime import (AgentRuntime, Limits, ScriptedPlanner,
                            SessionMemory, Tool)
from orchestration import run_app_pipeline, run_game_pipeline


def echo_tool(cost=0.0):
    return Tool("echo", lambda args: {"echo": args.get("text", "")},
                cost_usd=cost)


class RuntimeTest(unittest.TestCase):
    def test_tool_loop_and_memory(self):
        rt = AgentRuntime([echo_tool()])
        res = rt.run_task("powiedz czesc", ScriptedPlanner([
            {"type": "tool", "tool": "echo", "args": {"text": "czesc"}},
            {"type": "final", "text": "czesc"}]))
        self.assertTrue(res.ok)
        self.assertEqual(res.cost_usd, 0.0)
        self.assertEqual(rt.memory.tool_results[0]["output"],
                         {"echo": "czesc"})
        self.assertEqual(rt.memory.messages[0]["role"], "user")

    def test_step_limit(self):
        rt = AgentRuntime([echo_tool()], Limits(max_steps=2))
        res = rt.run_task("x", ScriptedPlanner(
            [{"type": "tool", "tool": "echo", "args": {}}] * 5))
        self.assertFalse(res.ok)
        self.assertIn("limit krokow", res.blocked)

    def test_cost_limit_blocks_paid_tool(self):
        rt = AgentRuntime([echo_tool(cost=2.0)],
                          Limits(max_cost_usd=1.0, confirm_over_usd=10.0))
        res = rt.run_task("x", ScriptedPlanner([
            {"type": "tool", "tool": "echo", "args": {}}]))
        self.assertFalse(res.ok)
        self.assertIn("limit kosztu", res.blocked)

    def test_confirm_over_usd_fail_closed(self):
        rt = AgentRuntime([echo_tool(cost=0.5)],
                          Limits(max_cost_usd=5.0, confirm_over_usd=0.1))
        res = rt.run_task("x", ScriptedPlanner([
            {"type": "tool", "tool": "echo", "args": {}}]))
        self.assertFalse(res.ok)
        self.assertIn("confirmOverUsd", res.blocked)

    def test_confirm_over_usd_approved(self):
        rt = AgentRuntime([echo_tool(cost=0.5)],
                          Limits(max_cost_usd=5.0, confirm_over_usd=0.1),
                          confirm=lambda tool, cost: True)
        res = rt.run_task("x", ScriptedPlanner([
            {"type": "tool", "tool": "echo", "args": {"text": "ok"}},
            {"type": "final", "text": "ok"}]))
        self.assertTrue(res.ok)
        self.assertEqual(res.cost_usd, 0.5)

    def test_unknown_tool_and_tool_error_do_not_kill_loop(self):
        def boom(args):
            raise RuntimeError("padlo")
        rt = AgentRuntime([Tool("boom", boom)])
        res = rt.run_task("x", ScriptedPlanner([
            {"type": "tool", "tool": "nie-ma", "args": {}},
            {"type": "tool", "tool": "boom", "args": {}},
            {"type": "final", "text": "dalej"}]))
        self.assertTrue(res.ok)
        self.assertEqual(len(rt.memory.tool_results), 2)

    def test_cancel_and_no_planner(self):
        rt = AgentRuntime([echo_tool()])
        self.assertIn("brak plannera", rt.run_task("x").blocked)
        rt.cancel("task-2")
        res = rt.run_task("x", ScriptedPlanner(
            [{"type": "final", "text": "nie"}]))
        self.assertEqual(res.blocked, "anulowane")

    def test_session_memory_snapshot_restore(self):
        mem = SessionMemory()
        mem.add("user", "brief")
        mem.remember("tier", "tier1_2d")
        restored = SessionMemory.restore(mem.snapshot())
        self.assertEqual(restored.facts["tier"], "tier1_2d")
        self.assertEqual(restored.messages[0]["text"], "brief")


class OrchestrationTest(unittest.TestCase):
    def test_game_pipeline_all_archetypes(self):
        for arch in ("narrative", "runner", "platformer2d", "puzzle"):
            out = run_game_pipeline("gra testowa", archetype=arch)
            self.assertTrue(out["ok"], (arch, out["errors"]))
            self.assertEqual(out["cost_usd"], 0.0)
            tools = [t["tool"] for t in out["trace"] if t["type"] == "tool"]
            self.assertEqual(tools, ["game.director", "game.mechanics",
                                     "game.narrative", "game.qa"])

    def test_app_pipeline_all_archetypes(self):
        for arch in ("lista-detail", "formularz", "dashboard", "czat",
                      "sklep", "galeria-foto"):
            out = run_app_pipeline("aplikacja testowa", archetype=arch)
            self.assertTrue(out["ok"], (arch, out["errors"]))
            self.assertEqual(out["cost_usd"], 0.0)

    def test_pipeline_respects_step_limit(self):
        out = run_game_pipeline("gra", limits=Limits(max_steps=2))
        self.assertFalse(out["ok"])


if __name__ == "__main__":
    unittest.main()
