#!/usr/bin/env python3
"""Eksporter JSON IR -> projekt Godot 4 (Tryb 0, pliki tekstowe).

Punkt 5 planu MVP: pętla produkcji Godot bez pobierania silnika.
Z projektu JSON IR (Kreator/Mind Map/Smart Assets/agenci) powstaje
tekstowy projekt Godota: project.godot, sceny .tscn, skrypty
GDScript z węzłów logiki i wyborów, placeholdery assetów (SVG),
mindmap.json i smart_assets.json jako dane JSON IR oraz manifest
z SHA-256. Walidator eksportu sprawdza strukturę i odwołania
(pliki, ext_resource, metody połączeń, cele scen, hashe).

Użycie:
  python3 godot_export.py projekt.json katalog_wyjsciowy
  python3 godot_export.py --check katalog_wyjsciowy
Kod wyjścia: 0 ok, 1 błędy walidacji, 2 nie da się wczytać.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

from validator import validate

ROOT_TYPES = {"menu": "Control", "dialogue": "Control",
              "ending": "Control", "level": "Node2D",
              "cutscene": "Node2D"}


def _slug(s):
    return re.sub(r"[^a-z0-9_]", "_", str(s).lower())


def _gd_value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    return json.dumps(str(v), ensure_ascii=False)


def _condition_gd(cond, variables):
    """Proste warunki IR -> GDScript; złożone zostają jako TODO."""
    if not cond:
        return None
    m = re.match(r"^([a-z0-9_]+)\s*(==|!=|>=|<=|>|<)\s*(.+)$", cond.strip())
    if m and m.group(1) in variables:
        var, op, raw = m.groups()
        raw = raw.strip()
        if raw in ("true", "false") or re.fullmatch(r"-?[0-9.]+", raw):
            return f"GameState.{var} {op} {raw}"
    return None  # nieznany warunek: eksport nie blokuje, oznacza TODO


def build_mind_map(doc):
    """Mind Map przepływu scen jako dane JSON IR (węzły + krawędzie)."""
    nodes = [{"id": s["id"], "kind": s.get("kind"),
              "title": s.get("title", s["id"])} for s in doc["scenes"]]
    edges = []
    for s in doc["scenes"]:
        for c in s.get("choices", []):
            edges.append({"from": s["id"], "to": c["target"],
                          "choice": c["id"], "label": c.get("label", ""),
                          "condition": c.get("condition"),
                          "invisible": bool(c.get("invisible"))})
        if s.get("next"):
            edges.append({"from": s["id"], "to": s["next"],
                          "choice": None, "label": "next"})
        if s.get("fail_forward"):
            edges.append({"from": s["id"], "to": s["fail_forward"],
                          "choice": None, "label": "fail_forward"})
    return {"ir_version": doc["ir_version"], "start_scene": doc["start_scene"],
            "nodes": nodes, "edges": edges}


def build_smart_assets(doc):
    """Smart Assets: asset + sceny i węzły logiki, z którymi występuje."""
    logic = {n["id"]: n for n in doc.get("logic_nodes", [])}
    out = []
    for a in doc.get("assets", []):
        scenes = [s["id"] for s in doc["scenes"]
                  if a["id"] in s.get("assets", [])]
        nodes = sorted({lid for s in doc["scenes"] if s["id"] in scenes
                        for lid in s.get("logic", [])})
        out.append({**a, "scenes": scenes,
                    "logic": [logic[n] for n in nodes if n in logic],
                    "placeholder_file": f"assets/{a['id']}.svg"
                    if a.get("origin") == "placeholder" else None})
    return {"ir_version": doc["ir_version"], "smart_assets": out}


def _scene_script(scene, variables):
    lines = [f"# Scena {scene['id']} ({scene.get('kind')}) — wygenerowana",
             "# z JSON IR przez Game Builder (eksporter Tryb 0).",
             f"extends {ROOT_TYPES.get(scene.get('kind'), 'Node2D')}", ""]
    for c in scene.get("choices", []):
        lines.append(f"func _on_choice_{_slug(c['id'])}() -> void:")
        guard = _condition_gd(c.get("condition"), variables)
        if c.get("condition") and guard is None:
            lines.append(f"\t# TODO warunek IR: {c['condition']}")
        if guard:
            lines.append(f"\tif not ({guard}):")
            lines.append("\t\treturn")
        lines.append(f'\tget_tree().change_scene_to_file('
                     f'"res://scenes/{c["target"]}.tscn")')
        lines.append("")
    if scene.get("next"):
        lines += ["func _on_next() -> void:",
                  f'\tget_tree().change_scene_to_file('
                  f'"res://scenes/{scene["next"]}.tscn")', ""]
    if scene.get("fail_forward"):
        lines += ["func _on_fail_forward() -> void:",
                  f'\tget_tree().change_scene_to_file('
                  f'"res://scenes/{scene["fail_forward"]}.tscn")', ""]
    return "\n".join(lines)


def _scene_tscn(scene):
    root = ROOT_TYPES.get(scene.get("kind"), "Node2D")
    out = ['[gd_scene load_steps=2 format=3]', "",
           f'[ext_resource type="Script" path="res://scripts/'
           f'{scene["id"]}.gd" id="1"]', "",
           f'[node name="{_slug(scene["id"])}" type="{root}"]',
           'script = ExtResource("1")', "",
           f'[node name="Title" type="Label" parent="."]',
           f'text = {json.dumps(scene.get("title", scene["id"]), ensure_ascii=False)}',
           ""]
    if scene.get("description"):
        out += ['[node name="Description" type="Label" parent="."]',
                f'text = {json.dumps(scene["description"], ensure_ascii=False)}',
                ""]
    y = 80
    for c in scene.get("choices", []):
        if c.get("invisible"):
            continue
        name = f"Btn_{_slug(c['id'])}"
        out += [f'[node name="{name}" type="Button" parent="."]',
                f'offset_top = {y}.0', f'offset_bottom = {y + 40}.0',
                f'text = {json.dumps(c.get("label", c["id"]), ensure_ascii=False)}',
                ""]
        y += 48
    for c in scene.get("choices", []):
        if c.get("invisible"):
            continue
        out.append(f'[connection signal="pressed" from="Btn_{_slug(c["id"])}" '
                   f'to="." method="_on_choice_{_slug(c["id"])}"]')
    return "\n".join(out) + "\n"


def _logic_script(node):
    lines = [f"# Węzeł logiki {node['id']} ({node.get('kind')}) z JSON IR.",
             "extends RefCounted", f'class_name Logic_{_slug(node["id"])}', ""]
    for k, v in sorted((node.get("params") or {}).items()):
        lines.append(f"const {_slug(k).upper()} = {_gd_value(v)}")
    lines += ["", "static func params() -> Dictionary:", "\treturn {"]
    for k, v in sorted((node.get("params") or {}).items()):
        lines.append(f"\t\t{json.dumps(k)}: {_gd_value(v)},")
    lines += ["\t}", ""]
    return "\n".join(lines)


def _placeholder_svg(asset):
    label = asset["id"]
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256">'
            '<rect width="256" height="256" fill="#2a1e5c"/>'
            f'<text x="128" y="128" fill="#ffffff" font-size="20" '
            f'text-anchor="middle">{label}</text></svg>\n')


def export_project(doc, outdir):
    """Eksportuje zwalidowany JSON IR; zwraca listę błędów (pusta = ok)."""
    rep = validate(doc)
    if not rep.ok:
        return rep.errors
    out = Path(outdir)
    (out / "scenes").mkdir(parents=True, exist_ok=True)
    (out / "scripts" / "logic").mkdir(parents=True, exist_ok=True)
    (out / "assets").mkdir(parents=True, exist_ok=True)
    variables = {v["id"] for v in doc.get("variables", [])}
    title = doc["project"].get("title", "Gra")
    files = {}

    def put(rel, text):
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        files[rel] = hashlib.sha256(text.encode()).hexdigest()

    put("project.godot", "\n".join([
        "; Projekt wygenerowany przez Game Builder z JSON IR (Tryb 0).",
        "config_version=5", "", "[application]", "",
        f'config/name={json.dumps(title, ensure_ascii=False)}',
        f'run/main_scene="res://scenes/{doc["start_scene"]}.tscn"',
        'config/features=PackedStringArray("4.3", "GL Compatibility")',
        "", "[autoload]", "",
        'GameState="*res://scripts/game_state.gd"', "",
        "[rendering]", "", 'renderer/rendering_method="gl_compatibility"',
        ""]))
    gs = ["# Stan gry ze zmiennych JSON IR.", "extends Node", ""]
    for v in doc.get("variables", []):
        gs.append(f"var {v['id']} = {_gd_value(v.get('initial'))}")
    put("scripts/game_state.gd", "\n".join(gs) + "\n")
    for s in doc["scenes"]:
        put(f"scenes/{s['id']}.tscn", _scene_tscn(s))
        put(f"scripts/{s['id']}.gd", _scene_script(s, variables))
    for n in doc.get("logic_nodes", []):
        put(f"scripts/logic/{n['id']}.gd", _logic_script(n))
    for a in doc.get("assets", []):
        if a.get("origin") == "placeholder":
            put(f"assets/{a['id']}.svg", _placeholder_svg(a))
    put("game.json", json.dumps(doc, ensure_ascii=False, indent=2,
                                sort_keys=True) + "\n")
    put("mindmap.json", json.dumps(build_mind_map(doc), ensure_ascii=False,
                                   indent=2) + "\n")
    put("smart_assets.json", json.dumps(build_smart_assets(doc),
                                        ensure_ascii=False, indent=2) + "\n")
    put("README.md", f"# {title}\n\nProjekt Godot 4 wygenerowany przez "
        "Game Builder z JSON IR (`game.json`). Sceny: `scenes/`, "
        "skrypty: `scripts/`, placeholdery: `assets/`. "
        "Otwórz `project.godot` w Godocie 4.\n")
    manifest = {"ir_version": doc["ir_version"],
                "project": doc["project"].get("id"),
                "start_scene": doc["start_scene"], "files": files}
    (out / "export-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True)
        + "\n", encoding="utf-8")
    return validate_export(out)


def validate_export(outdir):
    """Sprawdza strukturę eksportu i odwołania; zwraca listę błędów."""
    out = Path(outdir)
    errors = []
    for rel in ("project.godot", "game.json", "export-manifest.json",
                "mindmap.json", "smart_assets.json"):
        if not (out / rel).is_file():
            errors.append(f"brak pliku: {rel}")
    if errors:
        return errors
    try:
        doc = json.loads((out / "game.json").read_text(encoding="utf-8"))
        manifest = json.loads((out / "export-manifest.json")
                              .read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return [f"nie da się wczytać eksportu: {e}"]
    rep = validate(doc)
    errors += [f"JSON IR: {e}" for e in rep.errors]
    proj = (out / "project.godot").read_text(encoding="utf-8")
    m = re.search(r'run/main_scene="res://([^"]+)"', proj)
    if not m or not (out / m.group(1)).is_file():
        errors.append("project.godot: scena główna nie istnieje")
    scene_ids = {s["id"] for s in doc.get("scenes", [])}
    for s in doc.get("scenes", []):
        tscn_p, gd_p = out / "scenes" / f"{s['id']}.tscn", \
            out / "scripts" / f"{s['id']}.gd"
        if not tscn_p.is_file() or not gd_p.is_file():
            errors.append(f"scena {s['id']}: brak .tscn lub .gd")
            continue
        tscn, gd = tscn_p.read_text(encoding="utf-8"), \
            gd_p.read_text(encoding="utf-8")
        for res in re.findall(r'path="res://([^"]+)"', tscn):
            if not (out / res).is_file():
                errors.append(f"scena {s['id']}: brak zasobu {res}")
        for method in re.findall(r'method="([^"]+)"', tscn):
            if f"func {method}(" not in gd:
                errors.append(f"scena {s['id']}: brak metody {method}")
        for target in re.findall(r'change_scene_to_file\("res://scenes/'
                                 r'([^"]+)\.tscn"\)', gd):
            if target not in scene_ids:
                errors.append(f"scena {s['id']}: cel {target} nie istnieje")
    for n in doc.get("logic_nodes", []):
        if not (out / "scripts" / "logic" / f"{n['id']}.gd").is_file():
            errors.append(f"węzeł logiki {n['id']}: brak skryptu")
    for a in doc.get("assets", []):
        if a.get("origin") == "placeholder" and \
                not (out / "assets" / f"{a['id']}.svg").is_file():
            errors.append(f"asset {a['id']}: brak placeholdera")
    for rel, sha in manifest.get("files", {}).items():
        p = out / rel
        if not p.is_file():
            errors.append(f"manifest: brak pliku {rel}")
        elif hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            errors.append(f"manifest: hash niezgodny dla {rel}")
    return errors


def main(argv):
    if len(argv) == 3 and argv[1] == "--check":
        errors = validate_export(argv[2])
    elif len(argv) == 3:
        try:
            doc = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"nie da się wczytać {argv[1]}: {e}")
            return 2
        errors = export_project(doc, argv[2])
    else:
        print(__doc__)
        return 2
    if errors:
        for e in errors:
            print(f"BŁĄD: {e}")
        return 1
    print("eksport OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
