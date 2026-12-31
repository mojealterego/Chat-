import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from production_agents import (
    JobStatus,
    ProductionKind,
    ProductionOrchestrator,
    validate_plan,
)


class ProductionAgentsTests(unittest.TestCase):
    def setUp(self):
        self.orchestrator = ProductionOrchestrator()

    def test_cinema_plan_has_full_agent_chain_and_starts_with_showrunner(self):
        plan = self.orchestrator.create_plan("film-1", ProductionKind.CINEMA, "Film")
        self.assertEqual(plan.jobs[0].role_id, "showrunner")
        self.assertEqual(plan.jobs[0].status, JobStatus.READY)
        self.assertIn("cinema_release", {job.role_id for job in plan.jobs})

    def test_game_plan_contains_engine_and_qa_agents(self):
        plan = self.orchestrator.create_plan("game-1", ProductionKind.GAME, "Gra")
        ids = {job.role_id for job in plan.jobs}
        self.assertTrue({"engine", "playtest", "game_qa", "game_release"} <= ids)

    def test_dependencies_block_downstream_jobs(self):
        plan = self.orchestrator.create_plan("film-2", ProductionKind.CINEMA, "Film")
        self.assertEqual(self.orchestrator._job(plan, "screenwriter").status, JobStatus.BLOCKED)
        self.assertEqual(self.orchestrator._job(plan, "storyboard").status, JobStatus.BLOCKED)

    def test_human_gate_blocks_generation_until_approved(self):
        plan = self.orchestrator.create_plan("film-3", ProductionKind.CINEMA, "Film")
        self.assertEqual(self.orchestrator._job(plan, "avatar_video").status, JobStatus.BLOCKED)
        self.orchestrator.approve_gate(plan, "generation")
        self.assertEqual(self.orchestrator._job(plan, "avatar_video").status, JobStatus.BLOCKED)

    def test_start_submit_accept_advances_dependency(self):
        plan = self.orchestrator.create_plan("film-4", ProductionKind.CINEMA, "Film")
        self.orchestrator.start(plan, "showrunner")
        self.orchestrator.submit(plan, "showrunner", "bible-v1")
        self.orchestrator.accept(plan, "showrunner")
        self.assertEqual(self.orchestrator._job(plan, "screenwriter").status, JobStatus.READY)

    def test_accept_requires_artifact(self):
        plan = self.orchestrator.create_plan("film-5", ProductionKind.CINEMA, "Film")
        self.orchestrator.start(plan, "showrunner")
        with self.assertRaises(RuntimeError):
            self.orchestrator.accept(plan, "showrunner")

    def test_duration_is_limited_to_two_hours(self):
        with self.assertRaises(ValueError):
            self.orchestrator.create_plan("film-6", ProductionKind.CINEMA, "Film", 7201)

    def test_invalid_artifact_path_is_rejected(self):
        plan = self.orchestrator.create_plan("film-7", ProductionKind.CINEMA, "Film")
        self.orchestrator.start(plan, "showrunner")
        with self.assertRaises(ValueError):
            self.orchestrator.submit(plan, "showrunner", "../secret")

    def test_plan_validator_is_clean_for_built_in_roles(self):
        for kind in ProductionKind:
            plan = self.orchestrator.create_plan("p", kind, "Project")
            self.assertEqual(validate_plan(plan), [])


if __name__ == "__main__":
    unittest.main()
