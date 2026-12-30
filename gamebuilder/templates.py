#!/usr/bin/env python3
"""Szablony startowe Tier 1-2 (punkt 7 planu MVP).

Pięć gotowych szablonów z Kreatora Gier: każdy to komplet
JSON IR + GDD, który przechodzi walidator, walidatory QD, bramkę
wydania i automatyczny playtest, więc od razu pakuje się do .oxg
(placeholder-first, koszt 0 zł). Szablon jest punktem startu:
tytuł, styl i treść scen podmieniasz w edytorze/Mind Mapie,
struktura (graf, QTE fail-forward, budżety) zostaje poprawna.

W repo leżą tekstowe manifesty szablonów
(`examples/szablony/<id>.oxg-manifest.json`) — same paczki .oxg to
binarki ZIP i nie idą przez push tekstowy; generujesz je lokalnie:

  python3 templates.py list
  python3 templates.py pack narracyjna-noir /tmp/szablon.oxg
  python3 oxg.py verify /tmp/szablon.oxg
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdd import generate_gdd
from oxg import OxgError, pack_oxg, release_gate
from wizard import create_project

# id, tytuł, archetyp, styl, tier, brief
TEMPLATES = [
    {"id": "narracyjna-noir", "title": "Szablon: narracyjna noir",
     "archetype": "narrative", "style": "noir", "tier": "tier1_2d",
     "brief": "Rozgałęziona opowieść noir: DAG dialogów, wybór "
              "niewidoczny, QTE fail-forward, trzy zakończenia."},
    {"id": "platformer-2d", "title": "Szablon: platformer 2D",
     "archetype": "platformer2d", "style": "retro", "tier": "tier1_2d",
     "brief": "Klasyczna platformówka 2D: poziomy, monety, QTE "
              "z ścieżką porażki zamiast końca gry."},
    {"id": "runner", "title": "Szablon: runner",
     "archetype": "runner", "style": "jasny", "tier": "tier1_2d",
     "brief": "Endless runner: punkty, tempo, jedno zakończenie "
              "i szybki restart z menu."},
    {"id": "puzzle", "title": "Szablon: puzzle",
     "archetype": "puzzle", "style": "minimal", "tier": "tier1_2d",
     "brief": "Gra logiczna: plansze, podpowiedzi, postęp "
              "śledzony zmiennymi JSON IR."},
    {"id": "narracyjna-3d", "title": "Szablon: narracyjna 3D",
     "archetype": "narrative", "style": "fantasy", "tier": "tier2_3d",
     "brief": "Narracja Tier 2 (małe 3D): ten sam graf QD, "
              "większy budżet assetów na scenę (50 MB)."},
]


def get_template(template_id):
    for tpl in TEMPLATES:
        if tpl["id"] == template_id:
            return tpl
    raise ValueError(f"nieznany szablon {template_id!r}, "
                     f"dostępne: {[t['id'] for t in TEMPLATES]}")


def build_template(template_id):
    """Zwraca (doc JSON IR, gdd) szablonu; oba przechodzą bramkę."""
    tpl = get_template(template_id)
    doc = create_project(tpl["title"], tpl["archetype"], tpl["style"],
                         tpl["tier"])
    doc["project"]["id"] = tpl["id"]
    doc["provenance"] = {"created_by": "gamebuilder-template",
                         "template": tpl["id"], "ai_assets": []}
    gdd = generate_gdd(tpl["title"], tpl["archetype"], tpl["style"],
                       tpl["tier"], brief=tpl["brief"],
                       project_id=tpl["id"])
    return doc, gdd


def template_manifest(template_id):
    """Tekstowy manifest .oxg szablonu (do repo zamiast binarki)."""
    doc, gdd = build_template(template_id)
    gate = release_gate(doc, gdd)
    return {
        "template": template_id,
        "oxg_version": "1.0",
        "project": doc["project"],
        "scenes": [s["id"] for s in doc["scenes"]],
        "endings": [s["id"] for s in doc["scenes"]
                    if s.get("kind") == "ending"],
        "release_gate_ok": gate["ok"],
        "gate_errors": gate["errors"],
        "gate_warnings": gate["warnings"],
        "playtest": gate["checks"]["playtest"],
        "pack_command": f"python3 gamebuilder/templates.py pack "
                        f"{template_id} {template_id}.oxg",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="lista szablonów")
    p_pack = sub.add_parser("pack", help="szablon -> paczka .oxg")
    p_pack.add_argument("template")
    p_pack.add_argument("out")
    p_manifest = sub.add_parser("manifest", help="manifest tekstowy JSON")
    p_manifest.add_argument("template")
    args = parser.parse_args(argv)
    try:
        if args.cmd == "list":
            for tpl in TEMPLATES:
                print(f"{tpl['id']}: {tpl['title']} "
                      f"({tpl['archetype']}, {tpl['style']}, {tpl['tier']})")
            return 0
        if args.cmd == "manifest":
            print(json.dumps(template_manifest(args.template),
                             ensure_ascii=False, indent=2))
            return 0
        doc, gdd = build_template(args.template)
        manifest = pack_oxg(doc, args.out, gdd)
        print(f"OK {args.out}: {len(manifest['files']) + 1} plików, "
              f"playtest -> {manifest['playtest_ending']}")
        return 0
    except (OxgError, ValueError) as exc:
        print(f"BŁĄD: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
