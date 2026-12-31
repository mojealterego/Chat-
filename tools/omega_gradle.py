#!/usr/bin/env python3
"""Omega Gradle equivalent: deterministic build planning and execution gate."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

from omega_repositories import OmegaRepositoryChain
from omega_supply_chain import SupplyChainError, verify_lock
from supply_chain_gate import declared_dependencies, load_json, wrapper


@dataclass(frozen=True)
class OmegaBuildPlan:
    root: str
    offline: bool
    tasks: tuple[str, ...]
    commands: tuple[tuple[str, ...], ...]
    dependencies: int


class OmegaGradle:
    """Own build orchestrator; Gradle is an optional execution backend."""

    def __init__(self, root: Path):
        self.root = root
        self.chain = OmegaRepositoryChain()

    def validate_project(self) -> dict:
        wrapper_data = wrapper(self.root)
        lock = load_json(self.root / "supply-chain/omega-lock.json")
        lock_stats = verify_lock(lock)
        deps = declared_dependencies(self.root)
        routes = []
        for item in deps:
            if item["kind"] == "plugin":
                coordinate = f"plugin:{item['coordinate']}:{item['declared_version']}"
            elif item["declared_version"] == "managed-by-bom":
                continue
            else:
                coordinate = f"{item['coordinate']}:{item['declared_version']}"
            routes.append(self.chain.route(coordinate))
        return {"gradle_wrapper": wrapper_data["version"],
                "declared_dependencies": len(deps),
                "lock_artifacts": lock_stats["artifacts"],
                "routes": routes, "status": "PASS"}

    def plan(self, tasks=("assemble",), offline=True) -> OmegaBuildPlan:
        self.validate_project()
        normalized = tuple(task.strip() for task in tasks if task.strip())
        if not normalized:
            raise SupplyChainError("brak zadań Gradle")
        wrapper_path = self.root / "gradlew"
        executable = str(wrapper_path) if wrapper_path.is_file() else "./gradlew"
        prefix = (executable, "--offline", "--no-daemon") if offline else (executable, "--no-daemon")
        commands = tuple(prefix + (task,) for task in normalized)
        return OmegaBuildPlan(str(self.root), offline, normalized, commands,
                              len(declared_dependencies(self.root)))

    def run(self, plan: OmegaBuildPlan) -> list[dict]:
        if not (self.root / "gradlew").is_file():
            raise SupplyChainError("brak przypiętego gradlew; plan PASS, wykonanie NOT_RUN")
        results = []
        for command in plan.commands:
            result = subprocess.run(list(command), cwd=self.root, check=False,
                                    capture_output=True, text=True, timeout=1800)
            results.append({"command": list(command), "returncode": result.returncode,
                            "stdout_tail": result.stdout[-2000:],
                            "stderr_tail": result.stderr[-2000:]})
            if result.returncode != 0:
                raise SupplyChainError(f"Gradle task failed: {command[-1]}")
        return results


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--task", action="append", default=["assemble"])
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args(argv)
    try:
        runner = OmegaGradle(args.root)
        plan = runner.plan(args.task, offline=True)
        output = {"dependencies": plan.dependencies, "offline": plan.offline,
                  "tasks": plan.tasks, "commands": plan.commands, "status": "PASS"}
        if args.run:
            output["execution"] = runner.run(plan)
        print(json.dumps(output, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError, SupplyChainError) as exc:
        print(f"Omega Gradle error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
