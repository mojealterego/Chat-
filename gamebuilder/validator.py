#!/usr/bin/env python3
"""Walidator JSON IR Game Buildera (czysty stdlib, bez zaleznosci).

Sprawdza: strukture podstawowa wg schema/json-ir.schema.json (podzbior
reguł egzekwowany recznie), unikalnosc id, istnienie odwolan oraz audyt
grafu narracyjnego: osiagalnosc scen i zakonczen ze sceny startowej,
slepe uliczki (scena nie-bedaca zakonczeniem bez wyjscia), cykle
(ostrzezenie: cykl bez wyjscia do zakonczenia to blad).
Walidatory QD (baza wiedzy Quantic Dream, punkt 4 MVP):
- DAG narracji: podgraf scen dialogue/cutscene musi byc acykliczny;
- wybory niewidoczne: wymagaja condition na zadeklarowanej zmiennej,
  scena dialogowa nie moze miec samych wyborow niewidocznych;
- QTE fail-forward: scena z wezlem logiki qte musi miec fail_forward
  do innej sceny (porazka zmienia historie, nie konczy gry);
- budzety assetow: suma size_mb assetow sceny <= budzet tieru
  (tier1 25, tier2 50, tier3 100, tier4 150 MB; mozna nadpisac
  project.scene_asset_budget_mb).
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
# Budzety assetow na scene (MB) wg tieru — punkt odniesienia QD:
# postac z bliska ~25 MB, scena historycznie 100-150 MB (tier4).
SCENE_ASSET_BUDGET_MB = {"tier1_2d": 25, "tier2_3d": 50,
                         "tier3_aa": 100, "tier4_aaa": 150}
CONDITION_KEYWORDS = {"true", "false", "and", "or", "not"}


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

    # --- Walidatory QD (punkt 4 MVP) ---
    variables = {v.get("id") for v in doc.get("variables", [])
                 if isinstance(v, dict)}

    def condition_vars(cond):
        return {t for t in re.findall(r"[a-z][a-z0-9_]*", cond or "")
                if t not in CONDITION_KEYWORDS}

    for sid, scene in scene_by_id.items():
        choices = scene.get("choices", [])
        for var in sorted(set(scene.get("set", {})) - variables):
            rep.error(f"scena {sid}: efekt set odwoluje sie do "
                      f"niezadeklarowanej zmiennej {var!r}")
        for choice in choices:
            for var in sorted(set(choice.get("set", {})) - variables):
                rep.error(f"scena {sid}: efekt set wyboru "
                          f"{choice.get('id')!r} odwoluje sie do "
                          f"niezadeklarowanej zmiennej {var!r}")
            cond = choice.get("condition")
            for var in sorted(condition_vars(cond) - variables):
                rep.error(f"scena {sid}: warunek wyboru odwoluje sie do "
                          f"niezadeklarowanej zmiennej {var!r}")
            if choice.get("invisible") and not cond:
                rep.error(f"scena {sid}: wybor niewidoczny "
                          f"{choice.get('id')!r} bez condition "
                          f"(QD: niewidoczny wybor musi byc sledzony zmienna)")
        if (scene.get("kind") == "dialogue" and choices
                and all(c.get("invisible") for c in choices)):
            rep.error(f"scena {sid}: same wybory niewidoczne "
                      f"(gracz nie ma jawnej decyzji)")
        # QTE fail-forward.
        qte_nodes = [ref for ref in scene.get("logic", [])
                     if logic_by_id.get(ref, {}).get("kind") == "qte"]
        if qte_nodes:
            ff = scene.get("fail_forward")
            if not ff:
                rep.error(f"scena {sid}: QTE {qte_nodes} bez fail_forward "
                          f"(QD: porazka QTE zmienia historie, nie konczy gry)")
            elif ff == sid:
                rep.error(f"scena {sid}: fail_forward prowadzi do samej siebie")
            for ref in qte_nodes:
                window = logic_by_id[ref].get("params", {}).get("window_ms")
                if window is not None and not (isinstance(window, (int, float))
                                               and window > 0):
                    rep.error(f"wezel QTE {ref}: window_ms musi byc > 0")

    # DAG narracji: podgraf dialogue/cutscene acykliczny.
    narrative = {sid for sid, s in scene_by_id.items()
                 if s.get("kind") in ("dialogue", "cutscene")}
    ncolor = {sid: 0 for sid in narrative}

    def ndfl(node, path):
        ncolor[node] = 1
        for nxt in edges.get(node, []):
            if nxt not in narrative:
                continue
            if ncolor[nxt] == 1:
                rep.error("graf narracyjny QD nie jest DAG: cykl "
                          + " -> ".join(path[path.index(nxt):] + [nxt]))
            elif ncolor[nxt] == 0:
                ndfl(nxt, path + [nxt])
        ncolor[node] = 2

    for sid in sorted(narrative):
        if ncolor[sid] == 0:
            ndfl(sid, [sid])

    # Budzety assetow na scene.
    budget = project.get("scene_asset_budget_mb")
    if budget is None:
        budget = SCENE_ASSET_BUDGET_MB.get(project.get("tier"))
    if budget is not None:
        for sid, scene in scene_by_id.items():
            total = 0.0
            for ref in scene.get("assets", []):
                size = asset_by_id.get(ref, {}).get("size_mb")
                if size is None:
                    if asset_by_id.get(ref, {}).get("kind") in ("sprite", "model3d"):
                        rep.warn(f"asset {ref}: brak size_mb, budzet sceny "
                                 f"{sid} liczony bez niego")
                    continue
                if not isinstance(size, (int, float)) or size < 0:
                    rep.error(f"asset {ref}: size_mb musi byc liczba >= 0")
                    continue
                total += size
            if total > budget:
                rep.error(f"scena {sid}: budzet assetow przekroczony "
                          f"({total:g} MB > {budget:g} MB dla tieru "
                          f"{project.get('tier')})")

    # Provenance assetow AI (bramka wydania / AI Asset Ledger).
    ai_ids = {e.get("asset_id") for e in doc.get("provenance", {}).get("ai_assets", [])}
    for aid, asset in asset_by_id.items():
        if asset.get("origin") not in ASSET_ORIGINS:
            rep.error(f"asset {aid}: nieznany origin {asset.get('origin')!r}")
        if not asset.get("license"):
            rep.error(f"asset {aid}: brak license")
        if asset.get("origin") == "generated_ai" and aid not in ai_ids:
            rep.error(f"asset {aid}: generated_ai bez wpisu w provenance.ai_assets")

    # Glosy i dialogi (punkt 8): glos osoby (cloned/recorded) wymaga
    # consent_ref do rejestru zgod; kwestie dialogowe odwolujace sie
    # do voice_id musza wskazywac zadeklarowany glos.
    voice_by_id = _check_ids(doc.get("voices", []), "voices", rep)
    for vid, voice in voice_by_id.items():
        if voice.get("kind") not in ("synthetic", "cloned", "recorded"):
            rep.error(f"glos {vid}: nieznany kind {voice.get('kind')!r}")
        if voice.get("kind") in ("cloned", "recorded") \
                and not voice.get("consent_ref"):
            rep.error(f"glos {vid}: {voice.get('kind')} bez consent_ref "
                      "(zgoda glosowa wymagana)")
    for sid, scene in scene_by_id.items():
        for line in scene.get("dialogue", []):
            if not isinstance(line, dict) or not line.get("speaker") \
                    or not line.get("text"):
                rep.error(f"scena {sid}: kwestia dialogue bez speaker/text")
                continue
            vid = line.get("voice_id")
            if vid and vid not in voice_by_id:
                rep.error(f"scena {sid}: dialogue odwoluje sie do "
                          f"niezadeklarowanego glosu {vid!r}")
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
