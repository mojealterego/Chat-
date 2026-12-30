#!/usr/bin/env python3
"""Wlasny runtime agentow Chat+ (zamiennik hermes-mobile / Kai /
PhoneClaw / Rivo-Agent-Application z rejestru integracji).

Petla narzedzi: planner (model lokalny albo mock) wybiera akcje
{"type": "tool", "tool": nazwa, "args": {...}} albo
{"type": "final", "text": ...}. Runtime egzekwuje limity krokow
i kosztu, bramke confirmOverUsd (narzedzie drozsze niz prog wymaga
potwierdzenia czlowieka, brak potwierdzenia = fail-closed) oraz
pamiec sesji. Koszt 0 zl: narzedzia lokalne maja koszt 0, platne
adaptery BYOK deklaruja koszt i przechodza przez bramke.
"""
import itertools
import json
import time
from dataclasses import dataclass, field


@dataclass
class Tool:
    name: str
    handler: object                 # callable(args: dict) -> dict
    description: str = ""
    cost_usd: float = 0.0           # 0 = lokalne, 0 zl


@dataclass
class Limits:
    max_steps: int = 12
    max_cost_usd: float = 0.0       # twardy limit lacznego kosztu
    confirm_over_usd: float = 0.0   # prog confirmOverUsd na narzedzie


@dataclass
class SessionMemory:
    """Pamiec sesji: wiadomosci, fakty, wyniki narzedzi."""
    messages: list = field(default_factory=list)
    facts: dict = field(default_factory=dict)
    tool_results: list = field(default_factory=list)

    def add(self, role, text):
        self.messages.append({"role": role, "text": text})

    def remember(self, key, value):
        self.facts[key] = value

    def snapshot(self):
        return json.dumps({"messages": self.messages, "facts": self.facts,
                           "tool_results": self.tool_results},
                          ensure_ascii=False)

    @classmethod
    def restore(cls, data):
        d = json.loads(data)
        return cls(messages=d["messages"], facts=d["facts"],
                   tool_results=d["tool_results"])


@dataclass
class RunResult:
    ok: bool
    task_id: str
    final: str = ""
    steps: int = 0
    cost_usd: float = 0.0
    trace: list = field(default_factory=list)
    blocked: str = ""               # powod zatrzymania (limit/bramka)


class AgentRuntime:
    """Kontrakt AgentRuntime z contracts.py, implementacja wlasna."""

    def __init__(self, tools=(), limits=None, confirm=None):
        self.tools = {t.name: t for t in tools}
        self.limits = limits or Limits()
        # confirm(tool, cost_usd) -> bool; brak = odmowa (fail-closed)
        self.confirm = confirm
        self.memory = SessionMemory()
        self._cancelled = set()
        self._ids = itertools.count(1)

    def register(self, tool):
        self.tools[tool.name] = tool

    def cancel(self, task_id):
        self._cancelled.add(task_id)

    def run_task(self, brief, planner=None):
        """planner(state) -> akcja; state: brief, memory, trace, tools."""
        task_id = f"task-{next(self._ids)}"
        result = RunResult(ok=False, task_id=task_id)
        self.memory.add("user", brief)
        if planner is None:
            result.blocked = "brak plannera (model lokalny niedostepny)"
            return result
        while result.steps < self.limits.max_steps:
            if task_id in self._cancelled:
                result.blocked = "anulowane"
                return result
            state = {"brief": brief, "memory": self.memory,
                     "trace": result.trace,
                     "tools": sorted(self.tools)}
            action = planner(state) or {}
            result.steps += 1
            if action.get("type") == "final":
                result.ok = True
                result.final = str(action.get("text", ""))
                self.memory.add("assistant", result.final)
                result.trace.append({"step": result.steps, "type": "final"})
                return result
            if action.get("type") != "tool":
                result.blocked = f"nieznana akcja {action.get('type')!r}"
                return result
            name = action.get("tool", "")
            tool = self.tools.get(name)
            if tool is None:
                result.trace.append({"step": result.steps, "type": "tool",
                                     "tool": name, "error": "brak narzedzia"})
                self.memory.tool_results.append(
                    {"tool": name, "error": "brak narzedzia"})
                continue
            if result.cost_usd + tool.cost_usd > self.limits.max_cost_usd:
                result.blocked = (
                    f"limit kosztu {self.limits.max_cost_usd} USD "
                    f"(narzedzie {name}: {tool.cost_usd} USD)")
                return result
            if tool.cost_usd > self.limits.confirm_over_usd:
                approved = bool(self.confirm
                                and self.confirm(tool, tool.cost_usd))
                if not approved:
                    result.blocked = (
                        f"confirmOverUsd: {name} kosztuje "
                        f"{tool.cost_usd} USD > prog "
                        f"{self.limits.confirm_over_usd} USD, "
                        "brak potwierdzenia")
                    return result
            started = time.monotonic()
            try:
                output = tool.handler(action.get("args") or {})
                error = ""
            except Exception as exc:            # narzedzie nie zabija petli
                output, error = {}, f"{type(exc).__name__}: {exc}"
            result.cost_usd += tool.cost_usd
            entry = {"step": result.steps, "type": "tool", "tool": name,
                     "cost_usd": tool.cost_usd,
                     "ms": round((time.monotonic() - started) * 1000, 1)}
            if error:
                entry["error"] = error
            result.trace.append(entry)
            self.memory.tool_results.append(
                {"tool": name, "output": output, "error": error})
        result.blocked = f"limit krokow {self.limits.max_steps}"
        return result


class ScriptedPlanner:
    """Deterministyczny planner testowy/demo (mock modelu)."""

    def __init__(self, actions):
        self.actions = list(actions)

    def __call__(self, state):
        if self.actions:
            return self.actions.pop(0)
        return {"type": "final", "text": "gotowe"}
