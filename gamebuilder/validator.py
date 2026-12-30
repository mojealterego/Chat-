#!/usr/bin/env python3
"""Walidator JSON IR Game Buildera (czysty stdlib, bez zaleznosci).

Sprawdza: strukture podstawowa wg schema/json-ir.schema.json (podzbior
reguł egzekwowany recznie), unikalnosc id, istnienie odwolan oraz audyt
grafu narracyjnego: osiagalnosc scen i zakonczen ze sceny startowej,
slepe uliczki (scena nie-bedaca zakonczeniem bez wyjscia), cykle
(ostrzezenie: cykl bez wyjscia do zakonczenia to blad).
Provenance: asset generated_ai musi miec wpis w provenance.ai_assets.

Uzycie: python3 validator.py <projekt.json> [--json]
Kod wyjscia: 0 ok, 1 bledy, 2 nie da sie wczytac.
"""
import json
import re
import sys
from collections import deque

SCENE_KINDS = {"menu", "level", "dialogue", "cutscene", "ending"}
ASSET_ORIGINS = {"placeholder", "own", "generated_ai", "licensed"}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)

    @property
    def ok(self):
        return not self.errors


def _check_ids(items, label, rep):
    seen = {}
    for it in items:
        if not isinstance(it, dict) or "id" not in it:
            rep.error(f"{label}: element bez pola id: {it!r}")
            continue
        i = it["id"]
        if not isinstance(i, str) or not ID_RE.match(i):
            rep.error(f"{label}: niepoprawne id {i!r}")
        if i in seen:
            rep.error(f"{label}: zdublowane id {i!r}")
        seen[i] = it
    return seen


def validate(doc):
    rep = Report()
    if not isinstance(doc, dict):
        rep.error("dokument nie jest obiektem JSON")
        return rep
    for field in ("ir_version", "project", "start_scene", "scenes"):
        if field not in doc:
            rep.error(f"brak wymaganego pola: {field}")
    if rep.errors:
        return rep
    if not re.match(r"^1\.[0-9]+$", str(doc["ir_version"])):
        rep.error(f"nieobslugiwana wersja JSON IR: {doc['ir_version']!r} (oczekiwana 1.x)")
    project = doc["project"]
    if not isinstance(project, dict) or not project.get("title"):
        rep.error("project.title jest wymagany")
    scenes = doc["scenes"]
    if not isinstance(scenes, list) or not scenes:
        rep.error("scenes musi byc niepusta lista")
        return rep
    scene_by_id = _check_ids(scenes, "scenes", rep)
    logic_by_id = _check_ids(doc.get("logic_nodes", []), "logic_nodes", rep)
    asset_by_id = _check_ids(doc.get("assets", []), "assets", rep)

    start = doc["start_scene"]
    if start not in scene_by_id:
        rep.error(f"start_scene {start!r} nie istnieje wsrod scen")

    edges = {}
    endings = set()
    for sid, scene in scene_by_id.items():
        kind = scene.get("kind")
        if kind not in SCENE_KINDS:
            rep.error(f"scena {sid}: nieznany kind {kind!r}")
        if kind == "ending":
            endings.add(sid)
        targets = []
        if scene.get("next"):
            targets.append(scene["next"])
        for choice in scene.get("choices", []):
            if not choice.get("label"):
                rep.error(f"scena {sid}: wybor bez label")
            targets.append(choice.get("target"))
        if scene.get("fail_forward"):
            targets.append(scene["fail_forward"])
        for t in targets:
            if t not in scene_by_id:
                rep.error(f"scena {sid}: odwolanie do nieistniejacej sceny {t!r}")
        edges[sid] = [t for t in targets if t in scene_by_id]
        for ref in scene.get("assets", []):
            if ref not in asset_by_id:
                rep.error(f"scena {sid}: nieistniejacy asset {ref!r}")
        for ref in scene.get("logic", []):
            if ref not in logic_by_id:
                rep.error(f"scena {sid}: nieistniejacy wezel logiki {ref!r}")
        if kind != "ending" and not targets:
            rep.error(f"scena {sid}: slepa uliczka (nie jest ending i nie ma wyjscia)")

    if not endings:
        rep.error("brak sceny ending: gra nie ma zakonczenia")

    # Osiagalnosc ze startu (BFS).
    reachable = set()
    if start in scene_by_id:
        queue = deque([start])
        reachable.add(start)
        while queue:
            cur = queue.popleft()
            for nxt in edges.get(cur, []):
                if nxt not in reachable:
                    reachable.add(nxt)
                    queue.append(nxt)
    for sid in scene_by_id:
        if sid not in reachable:
            rep.warn(f"scena {sid}: nieosiagalna ze sceny startowej")
    reachable_endings = endings & reachable
    if endings and not reachable_endings:
        rep.error("zadne zakonczenie nie jest osiagalne ze sceny startowej")

    # Sceny, z ktorych nie da sie dojsc do zadnego zakonczenia
    # (w tym cykle bez wyjscia) — graf odwrocony od zakonczen.
    can_finish = set(endings)
    queue = deque(endings)
    reverse = {}
    for src, dsts in edges.items():
        for d in dsts:
            reverse.setdefault(d, []).append(src)
    while queue:
        cur = queue.popleft()
        for prev in reverse.get(cur, []):
            if prev not in can_finish:
                can_finish.add(prev)
                queue.append(prev)
    for sid in sorted(reachable - can_finish):
        rep.error(f"scena {sid}: z tej sceny nie da sie dojsc do zakonczenia (cykl/softlock)")

    # Cykle osiagalne (ostrzezenie, jesli maja wyjscie do zakonczenia).
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {sid: WHITE for sid in scene_by_id}
    cycles = []

    def dfs(node, path):
        color[node] = GRAY
        for nxt in edges.get(node, []):
            if color[nxt] == GRAY:
                cycles.append(path[path.index(nxt):] + [nxt])
            elif color[nxt] == WHITE:
                dfs(nxt, path + [nxt])
        color[node] = BLACK

    sys.setrecursionlimit(10000)
    for sid in scene_by_id:
        if color[sid] == WHITE:
            dfs(sid, [sid])
    for cyc in cycles:
        if all(n in can_finish for n in cyc):
            rep.warn("cykl w grafie (ma wyjscie do zakonczenia): " + " -> ".join(cyc))

    # Provenance assetow AI (bramka wydania / AI Asset Ledger).
    ai_ids = {e.get("asset_id") for e in doc.get("provenance", {}).get("ai_assets", [])}
    for aid, asset in asset_by_id.items():
        if asset.get("origin") not in ASSET_ORIGINS:
            rep.error(f"asset {aid}: nieznany origin {asset.get('origin')!r}")
        if not asset.get("license"):
            rep.error(f"asset {aid}: brak license")
        if asset.get("origin") == "generated_ai" and aid not in ai_ids:
            rep.error(f"asset {aid}: generated_ai bez wpisu w provenance.ai_assets")
    return rep


def main(argv):
    args = [a for a in argv[1:] if a != "--json"]
    as_json = "--json" in argv
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"BLAD WCZYTANIA: {exc}")
        return 2
    rep = validate(doc)
    if as_json:
        print(json.dumps({"ok": rep.ok, "errors": rep.errors,
                          "warnings": rep.warnings}, ensure_ascii=False, indent=2))
    else:
        for w in rep.warnings:
            print(f"OSTRZEZENIE: {w}")
        for e in rep.errors:
            print(f"BLAD: {e}")
        print("WYNIK: " + ("OK" if rep.ok else f"{len(rep.errors)} bledow"))
    return 0 if rep.ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
