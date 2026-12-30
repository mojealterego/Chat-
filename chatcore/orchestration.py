#!/usr/bin/env python3
"""Orkiestracja rol Game/App Buildera na wlasnym runtime agentow.

Kazda rola to narzedzie runtime'u (koszt 0 zl, lokalnie): rezyser /
mechanika / narracja / QA dla gry oraz produkt / UX / dane / QA dla
aplikacji. Dokument przechodzi dalej tylko po walidatorze danego
buildera; QA zwraca bledy do pamieci sesji. Model lokalny (GGUF)
podmieni deterministyczne kreatory, gdy wejdzie intake wag —
kontrakt rol i limity runtime'u zostaja bez zmian.
"""
import copy
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
for _p in (ROOT, ROOT / "gamebuilder", ROOT / "appbuilder"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from agents_runtime import AgentRuntime, Limits, ScriptedPlanner, Tool  # noqa: E402

GAME_ROLES = ("director", "mechanics", "narrative", "qa")
APP_ROLES = ("product", "ux", "data", "qa")


def _load(name, path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _game_tools(box):
    game_validate = _load("game_validator",
                          ROOT / "gamebuilder" / "validator.py").validate
    create_project = _load("game_wizard",
                           ROOT / "gamebuilder" / "wizard.py").create_project

    def director(args):
        box["doc"] = create_project(
            args.get("title", "Moja gra"),
            archetype=args.get("archetype", "narrative"),
            style=args.get("style", "noir"), tier=args.get("tier", "tier1_2d"))
        return {"scenes": len(box["doc"]["scenes"])}

    def mechanics(args):
        doc = box["doc"]
        doc.setdefault("logic_nodes", []).append(
            {"id": "runtime-qte", "kind": "qte",
             "params": {"window_ms": 3000, "fail_forward": True}})
        return {"logic_nodes": len(doc["logic_nodes"])}

    def narrative(args):
        doc = box["doc"]
        doc.setdefault("variables", []).append(
            {"id": "zaufanie", "type": "int", "initial": 0})
        return {"variables": len(doc["variables"])}

    def qa(args):
        report = game_validate(box["doc"])
        box["errors"] = list(getattr(report, "errors", []) or [])
        return {"ok": not box["errors"], "errors": box["errors"]}

    return [Tool("game.director", director, "Rezyser/GDD: szkielet gry"),
            Tool("game.mechanics", mechanics, "Mechanika: wezly logiki"),
            Tool("game.narrative", narrative, "Narracja: zmienne fabuly"),
            Tool("game.qa", qa, "QA: walidator JSON IR gry")]


def _app_tools(box):
    app_wizard = _load("app_wizard", ROOT / "appbuilder" / "wizard.py")
    app_validator = _load("app_validator",
                          ROOT / "appbuilder" / "validator.py")

    def product(args):
        box["doc"] = app_wizard.generate(
            args.get("archetype", "lista-detail"),
            title=args.get("title", "Moja aplikacja"),
            style=args.get("style", "prestige"))
        return {"screens": len(box["doc"]["screens"])}

    def ux(args):
        doc = box["doc"]
        doc["app"]["style"] = args.get("style", doc["app"].get("style"))
        return {"style": doc["app"]["style"]}

    def data(args):
        return {"data_models": len(box["doc"].get("data_models", []))}

    def qa(args):
        report = app_validator.validate(box["doc"])
        box["errors"] = list(getattr(report, "errors", []) or [])
        return {"ok": not box["errors"], "errors": box["errors"]}

    return [Tool("app.product", product, "Produkt: archetyp aplikacji"),
            Tool("app.ux", ux, "UX: styl i nawigacja"),
            Tool("app.data", data, "Dane: modele i uprawnienia"),
            Tool("app.qa", qa, "QA: walidator JSON IR aplikacji")]


def _run(tools, order, brief, args, limits=None):
    box = {"doc": None, "errors": []}
    runtime = AgentRuntime(tools(box), limits=limits or Limits())
    actions = [{"type": "tool", "tool": name, "args": args}
               for name in order]
    actions.append({"type": "final", "text": "potok zakonczony"})
    result = runtime.run_task(brief, planner=ScriptedPlanner(actions))
    runtime.memory.remember("errors", box["errors"])
    return {"ok": bool(result.ok and box["doc"] and not box["errors"]),
            "doc": copy.deepcopy(box["doc"]), "errors": box["errors"],
            "trace": result.trace, "cost_usd": result.cost_usd,
            "memory": runtime.memory.snapshot()}


def run_game_pipeline(brief, title="Moja gra", archetype="narrative",
                      style="noir", tier="tier1_2d", limits=None):
    return _run(_game_tools,
                [f"game.{r}" for r in GAME_ROLES], brief,
                {"title": title, "archetype": archetype,
                 "style": style, "tier": tier}, limits)


def run_app_pipeline(brief, title="Moja aplikacja",
                     archetype="lista-detail", style="prestige",
                     limits=None):
    return _run(_app_tools, [f"app.{r}" for r in APP_ROLES], brief,
                {"title": title, "archetype": archetype,
                 "style": style}, limits)
