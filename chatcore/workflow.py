#!/usr/bin/env python3
"""Wlasny silnik workflow Chat+ (zamiennik dify / Flowise z intake;
dify ma zmodyfikowane Apache-2.0 z ograniczeniami, Flowise enterprise/
komercyjne — mechanike wezlow implementujemy wlasna, kodu nie kopiujemy).

Workflow to graf wezlow:
  {"id": ..., "kind": "task", "handler": nazwa, "next": id|None,
   "retries": n}
  {"id": ..., "kind": "condition", "expr": "zmienna > 3",
   "on_true": id|None, "on_false": id|None}
Handler: callable(ctx) -> dict aktualizujacy zmienne ctx["vars"].
Warunki: bezpieczny ewaluator AST (porownania, and/or/not, liczby,
napisy, zmienne) — bez eval, bez wywolan funkcji.
Retry: wezel zadania ponawiany do retries razy; kazda proba i kazdy
wezel trafiaja do dziennika (journal) z wynikiem i bledem.
Limity: max_steps chroni przed petla w grafie (fail-closed).
"""
import ast
import itertools
from dataclasses import dataclass, field

NODE_KINDS = ("task", "condition")


@dataclass
class WorkflowRun:
    ok: bool = False
    run_id: str = ""
    vars: dict = field(default_factory=dict)
    journal: list = field(default_factory=list)  # wpisy dziennika
    blocked: str = ""


def validate_workflow(nodes, start):
    """Walidacja grafu przed uruchomieniem. Zwraca liste bledow."""
    errors = []
    if not isinstance(nodes, list) or not nodes:
        return ["workflow musi miec niepusta liste wezlow"]
    ids = [n.get("id") for n in nodes if isinstance(n, dict)]
    if len(ids) != len(set(ids)):
        errors.append("zduplikowane id wezlow")
    known = set(ids)
    if start not in known:
        errors.append(f"wezel startowy {start!r} nie istnieje")
    for node in nodes:
        if not isinstance(node, dict) or not node.get("id"):
            errors.append("wezel bez id")
            continue
        kind = node.get("kind")
        if kind not in NODE_KINDS:
            errors.append(f"wezel {node['id']}: nieznany kind {kind!r}")
            continue
        if kind == "task":
            if not node.get("handler"):
                errors.append(f"wezel {node['id']}: task wymaga handler")
            retries = node.get("retries", 0)
            if not isinstance(retries, int) or retries < 0:
                errors.append(f"wezel {node['id']}: retries musi byc >= 0")
            nxt = node.get("next")
            if nxt is not None and nxt not in known:
                errors.append(f"wezel {node['id']}: next {nxt!r} nie istnieje")
        else:
            if not node.get("expr"):
                errors.append(f"wezel {node['id']}: condition wymaga expr")
            for key in ("on_true", "on_false"):
                target = node.get(key)
                if target is not None and target not in known:
                    errors.append(
                        f"wezel {node['id']}: {key} {target!r} nie istnieje")
    return errors


class _ConditionEval:
    """Bezpieczna ewaluacja wyrazenia warunku na zmiennych."""

    _OPS = {
        ast.Eq: lambda a, b: a == b,
        ast.NotEq: lambda a, b: a != b,
        ast.Lt: lambda a, b: a < b,
        ast.LtE: lambda a, b: a <= b,
        ast.Gt: lambda a, b: a > b,
        ast.GtE: lambda a, b: a >= b,
        ast.In: lambda a, b: a in b,
        ast.NotIn: lambda a, b: a not in b,
    }

    def __init__(self, variables):
        self.vars = variables

    def eval(self, expr):
        tree = ast.parse(expr, mode="eval")
        return bool(self._node(tree.body))

    def _node(self, node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            if node.id not in self.vars:
                raise KeyError(f"nieznana zmienna: {node.id}")
            return self.vars[node.id]
        if isinstance(node, ast.BoolOp):
            values = [self._node(v) for v in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not self._node(node.operand)
        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            op = self._OPS.get(type(node.ops[0]))
            if op is None:
                raise ValueError("niedozwolony operator porownania")
            return op(self._node(node.left), self._node(node.comparators[0]))
        raise ValueError(f"niedozwolony element wyrazenia: {type(node).__name__}")


class WorkflowEngine:
    """Silnik workflow: wezly, warunki, retry, dziennik."""

    def __init__(self, handlers=None, max_steps=100):
        self.handlers = dict(handlers or {})
        self.max_steps = max_steps
        self._ids = itertools.count(1)

    def register(self, name, handler):
        self.handlers[name] = handler

    def run(self, nodes, start, variables=None):
        result = WorkflowRun(run_id=f"wf-{next(self._ids)}",
                             vars=dict(variables or {}))
        errors = validate_workflow(nodes, start)
        if errors:
            result.blocked = "bledny workflow: " + "; ".join(errors)
            return result
        by_id = {n["id"]: n for n in nodes}
        current = start
        steps = 0
        while current is not None:
            if steps >= self.max_steps:
                result.blocked = (f"limit krokow {self.max_steps} "
                                  "(mozliwa petla w grafie)")
                return result
            steps += 1
            node = by_id[current]
            if node["kind"] == "condition":
                current = self._run_condition(node, result)
                if result.blocked:
                    return result
            else:
                current = self._run_task(node, result)
                if result.blocked:
                    return result
        result.ok = True
        return result

    def _run_condition(self, node, result):
        try:
            value = _ConditionEval(result.vars).eval(node["expr"])
        except (KeyError, ValueError, SyntaxError) as exc:
            result.journal.append({"node": node["id"], "kind": "condition",
                                   "ok": False, "error": str(exc)})
            result.blocked = f"wezel {node['id']}: {exc}"
            return None
        result.journal.append({"node": node["id"], "kind": "condition",
                               "ok": True, "expr": node["expr"],
                               "value": value})
        return node.get("on_true") if value else node.get("on_false")

    def _run_task(self, node, result):
        handler = self.handlers.get(node["handler"])
        if handler is None:
            result.journal.append({"node": node["id"], "kind": "task",
                                   "ok": False,
                                   "error": f"brak handlera {node['handler']}"})
            result.blocked = (f"wezel {node['id']}: brak handlera "
                              f"{node['handler']!r} (fail-closed)")
            return None
        attempts = node.get("retries", 0) + 1
        last_error = ""
        for attempt in range(1, attempts + 1):
            try:
                update = handler({"vars": result.vars, "node": node["id"],
                                  "attempt": attempt}) or {}
                if not isinstance(update, dict):
                    raise TypeError("handler musi zwracac dict albo None")
                result.vars.update(update)
                result.journal.append({"node": node["id"], "kind": "task",
                                       "ok": True, "attempt": attempt,
                                       "update": update})
                return node.get("next")
            except Exception as exc:  # retry obejmuje bledy handlera
                last_error = str(exc)
                result.journal.append({"node": node["id"], "kind": "task",
                                       "ok": False, "attempt": attempt,
                                       "error": last_error})
        result.blocked = (f"wezel {node['id']}: handler {node['handler']!r} "
                          f"padl po {attempts} probach: {last_error}")
        return None
