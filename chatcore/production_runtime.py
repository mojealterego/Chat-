"""Adapter ProductionOrchestrator -> Chat+ AgentRuntime.

Adapter nie udaje generatora mediów: wykonuje zarejestrowane narzędzie,
przekazuje je przez limity AgentRuntime i pozostawia artefakt w REVIEW do
akceptacji człowieka. Może używać zarówno lokalnego callable, jak i klienta
MCP zgodnego z chatcore.mcp.McpClient.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Any

from agents_runtime import AgentRuntime, Limits, ScriptedPlanner, Tool
from production_agents import JobStatus, ProductionOrchestrator, ProductionPlan


@dataclass
class ProductionExecution:
    role_id: str
    task_id: str = ""
    ok: bool = False
    artifact_id: str = ""
    blocked: str = ""
    trace: list[dict] = field(default_factory=list)


class ProductionRuntime:
    """Bezpieczny wykonawca pojedynczego joba produkcyjnego."""

    def __init__(self, orchestrator: ProductionOrchestrator | None = None,
                 mcp_client: Any | None = None,
                 limits: Limits | None = None):
        self.orchestrator = orchestrator or ProductionOrchestrator()
        self.mcp_client = mcp_client
        self.limits = limits or Limits(max_steps=4, max_cost_usd=0.0,
                                       confirm_over_usd=0.0)

    def run_job(self, plan: ProductionPlan, role_id: str,
                executor: Callable[[dict], Any], *, brief: str = "",
                cost_usd: float = 0.0,
                confirm: Callable[[Tool, float], bool] | None = None
                ) -> ProductionExecution:
        """Uruchamia READY job i składa wynik do REVIEW.

        Executor musi zwrócić dict zawierający artifact_id. Brak lub
        niepoprawny identyfikator kończy wykonanie fail-closed.
        """
        job = self.orchestrator.start(plan, role_id)
        output: dict[str, Any] = {}

        def guarded(args: dict) -> dict:
            value = executor(args)
            if not isinstance(value, dict):
                raise TypeError("executor musi zwrócić dict")
            output.update(value)
            return value

        tool = Tool(f"production.{role_id}", guarded,
                    description=f"Wykonanie roli produkcyjnej {role_id}",
                    cost_usd=cost_usd)
        runtime = AgentRuntime([tool], self.limits, confirm=confirm)
        planner = ScriptedPlanner([
            {"type": "tool", "tool": tool.name, "args": {"role_id": role_id}},
            {"type": "final", "text": "artefakt przekazany do weryfikacji"},
        ])
        result = runtime.run_task(brief or f"Wykonaj rolę {role_id}", planner)
        execution = ProductionExecution(role_id, result.task_id, result.ok,
                                        trace=result.trace, blocked=result.blocked)
        tool_errors = [entry.get("error") for entry in result.trace
                       if entry.get("type") == "tool" and entry.get("error")]
        if tool_errors:
            execution.ok = False
            execution.blocked = tool_errors[-1]
            job.status = JobStatus.REJECTED
            job.error = tool_errors[-1]
            return execution
        artifact_id = output.get("artifact_id", "")
        if not result.ok:
            job.status = JobStatus.REJECTED
            job.error = result.blocked or "AgentRuntime nie ukończył zadania"
            return execution
        if not isinstance(artifact_id, str) or not artifact_id or "/" in artifact_id or "\\" in artifact_id:
            job.status = JobStatus.REJECTED
            job.error = "executor nie dostarczył poprawnego artifact_id"
            execution.ok = False
            execution.blocked = job.error
            return execution
        self.orchestrator.submit(plan, role_id, artifact_id)
        execution.artifact_id = artifact_id
        return execution

    def run_mcp_job(self, plan: ProductionPlan, role_id: str,
                    tool_name: str, arguments: dict | None = None,
                    *, brief: str = "") -> ProductionExecution:
        """Wykonuje rolę przez wcześniej zainicjalizowany klient MCP."""
        if self.mcp_client is None:
            raise RuntimeError("brak klienta MCP")

        def call(_: dict) -> dict:
            response = self.mcp_client.call_tool(tool_name, arguments or {})
            if not isinstance(response, dict):
                raise TypeError("MCP musi zwrócić dict")
            artifact_id = response.get("artifact_id") or f"mcp-{role_id}-result"
            return {"artifact_id": artifact_id, "mcp": response}

        return self.run_job(plan, role_id, call,
                            brief=brief or f"MCP {tool_name} dla roli {role_id}")
