import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agents_runtime import Limits
from production_agents import JobStatus, ProductionKind, ProductionOrchestrator
from production_runtime import ProductionRuntime


class ProductionRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.o = ProductionOrchestrator()
        self.runtime = ProductionRuntime(self.o)

    def test_ready_job_runs_through_agent_runtime_to_review(self):
        plan = self.o.create_plan("r1", ProductionKind.CINEMA, "Film")
        result = self.runtime.run_job(plan, "showrunner",
                                      lambda _: {"artifact_id": "bible-v1"})
        self.assertTrue(result.ok)
        self.assertEqual(result.artifact_id, "bible-v1")
        self.assertEqual(plan.jobs[0].status, JobStatus.REVIEW)
        self.assertEqual(result.trace[0]["tool"], "production.showrunner")

    def test_blocked_job_cannot_be_executed(self):
        plan = self.o.create_plan("r2", ProductionKind.CINEMA, "Film")
        with self.assertRaises(RuntimeError):
            self.runtime.run_job(plan, "screenwriter",
                                 lambda _: {"artifact_id": "x"})

    def test_missing_artifact_fails_closed(self):
        plan = self.o.create_plan("r3", ProductionKind.CINEMA, "Film")
        result = self.runtime.run_job(plan, "showrunner", lambda _: {})
        self.assertFalse(result.ok)
        self.assertEqual(plan.jobs[0].status, JobStatus.REJECTED)
        self.assertIn("artifact_id", result.blocked)

    def test_executor_exception_is_not_hidden_as_success(self):
        plan = self.o.create_plan("r4", ProductionKind.CINEMA, "Film")

        def fail(_):
            raise ValueError("bad")

        result = self.runtime.run_job(plan, "showrunner", fail)
        self.assertFalse(result.ok)
        self.assertEqual(plan.jobs[0].status, JobStatus.REJECTED)
        self.assertIn("ValueError", plan.jobs[0].error)

    def test_paid_tool_requires_confirmation_via_agent_runtime(self):
        plan = self.o.create_plan("r5", ProductionKind.CINEMA, "Film")
        paid_runtime = ProductionRuntime(
            self.o, limits=Limits(max_steps=4, max_cost_usd=2.0))
        result = paid_runtime.run_job(plan, "showrunner",
                                      lambda _: {"artifact_id": "x"},
                                      cost_usd=1.0)
        self.assertFalse(result.ok)
        self.assertIn("confirmOverUsd", result.blocked)
        self.assertEqual(plan.jobs[0].status, JobStatus.REJECTED)

    def test_mcp_job_is_adapted_to_artifact(self):
        class FakeMcp:
            def call_tool(self, name, arguments):
                return {"artifact_id": f"{name}-v1", "arguments": arguments}

        runtime = ProductionRuntime(self.o, mcp_client=FakeMcp())
        plan = self.o.create_plan("r6", ProductionKind.CINEMA, "Film")
        result = runtime.run_mcp_job(plan, "showrunner", "project.bible", {"x": 1})
        self.assertTrue(result.ok)
        self.assertEqual(result.artifact_id, "project.bible-v1")
        self.assertEqual(plan.jobs[0].status, JobStatus.REVIEW)


if __name__ == "__main__":
    unittest.main()
