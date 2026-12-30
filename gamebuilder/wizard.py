#!/usr/bin/env python3
"""Kreator Gier Game Buildera: archetyp + styl + tier -> poprawny JSON IR.

Kod wlasny, czysty stdlib. Kreator tworzy grywalny szkielet na
placeholderach (koszt 0 zl), ktory przechodzi walidator z punktu 1
i walidatory QD (DAG narracji, QTE fail-forward, budzety assetow).
Archetypy: runner, platformer2d, puzzle, narrative.

Uzycie:
  python3 wizard.py --title "Latarnia" --archetype narrative \
      --style noir --tier tier1_2d > projekt.json
  python3 validator.py projekt.json
"""
import argparse
import json
import sys

from gdd import ARCHETYPES, TIERS, slugify

STYLES = ("noir", "jasny", "retro", "minimal", "fantasy", "sci-fi")


def _asset(aid, kind="sprite", size_mb=0.5):
    return {"id": aid, "kind": kind, "origin": "placeholder",
            "license": "own", "size_mb": size_mb}


def _base(title, archetype, style, tier):
    return {
        "ir_version": "1.0",
        "project": {"id": slugify(title), "title": title,
                    "archetype": archetype, "style": style,
                    "tier": tier, "language": "pl"},
        "start_scene": "menu",
        "variables": [],
        "logic_nodes": [],
        "assets": [_asset("tlo"), _asset("bohater")],
        "scenes": [],
        "provenance": {"created_by": "gamebuilder-wizard", "ai_assets": []},
    }


def _menu(target):
    return {"id": "menu", "kind": "menu", "title": "Menu glowne",
            "choices": [{"id": "graj", "label": "Graj", "target": target}]}


def _runner(doc):
    doc["variables"] = [{"id": "punkty", "type": "int", "initial": 0}]
    doc["logic_nodes"] = [
        {"id": "fizyka-biegu", "kind": "physics",
         "params": {"gravity": 980, "jump_velocity": 460, "speed": 320}},
        {"id": "ekonomia-punktow", "kind": "economy",
         "params": {"coin_value": 1, "revive_cost": 10}},
    ]
    doc["scenes"] = [
        _menu("bieg"),
        {"id": "bieg", "kind": "level", "title": "Bieg",
         "description": "Omijaj przeszkody, zbieraj monety.",
         "assets": ["tlo", "bohater"],
         "logic": ["fizyka-biegu", "ekonomia-punktow"],
         "choices": [
             {"id": "meta", "label": "Dotrzyj do mety", "target": "ending-meta"},
             {"id": "koniec", "label": "Zakoncz bieg", "target": "ending-koniec"}]},
        {"id": "ending-meta", "kind": "ending", "title": "Zakonczenie: meta"},
        {"id": "ending-koniec", "kind": "ending", "title": "Zakonczenie: koniec biegu"},
    ]
    return doc


def _platformer(doc):
    doc["variables"] = [{"id": "klucz", "type": "bool", "initial": False},
                        {"id": "monety", "type": "int", "initial": 0}]
    doc["logic_nodes"] = [
        {"id": "fizyka-skoku", "kind": "physics",
         "params": {"gravity": 980, "jump_velocity": 420}},
        {"id": "qte-most", "kind": "qte",
         "params": {"window_ms": 2500, "hold_alternative": True}},
    ]
    doc["scenes"] = [
        _menu("poziom1"),
        {"id": "poziom1", "kind": "level", "title": "Poziom 1",
         "description": "Zbierz klucz i przejdz most.",
         "assets": ["tlo", "bohater"], "logic": ["fizyka-skoku"],
         "choices": [
             {"id": "most", "label": "Przejdz chwiejny most", "target": "most"},
             {"id": "dom", "label": "Wroc do domu", "target": "ending-dom"}]},
        {"id": "most", "kind": "level", "title": "Chwiejny most",
         "description": "QTE: utrzymaj rownowage. Porazka nie konczy gry.",
         "assets": ["tlo", "bohater"], "logic": ["qte-most"],
         "fail_forward": "brzeg",
         "choices": [
             {"id": "dalej", "label": "Idziesz dalej", "target": "ending-swiatlo"}]},
        {"id": "brzeg", "kind": "dialogue", "title": "Brzeg rzeki",
         "description": "Wpadles do wody, ale zyjesz. Droga prowadzi dalej.",
         "next": "ending-swiatlo"},
        {"id": "ending-swiatlo", "kind": "ending", "title": "Zakonczenie: swiatlo"},
        {"id": "ending-dom", "kind": "ending", "title": "Zakonczenie: dom"},
    ]
    return doc


def _puzzle(doc):
    doc["variables"] = [{"id": "ruchy", "type": "int", "initial": 0}]
    doc["logic_nodes"] = [
        {"id": "reguly-planszy", "kind": "custom",
         "params": {"grid": "4x4", "win": "all_matched"}},
    ]
    doc["scenes"] = [
        _menu("plansza"),
        {"id": "plansza", "kind": "level", "title": "Plansza",
         "description": "Rozwiaz zagadke w jak najmniejszej liczbie ruchow.",
         "assets": ["tlo"], "logic": ["reguly-planszy"],
         "choices": [
             {"id": "rozwiazana", "label": "Zagadka rozwiazana",
              "target": "ending-wygrana"},
             {"id": "podpowiedz", "label": "Popros o podpowiedz",
              "target": "podpowiedz"}]},
        {"id": "podpowiedz", "kind": "dialogue", "title": "Podpowiedz",
         "description": "Podpowiedz kosztuje ruchy, ale nie konczy gry.",
         "next": "plansza"},
        {"id": "ending-wygrana", "kind": "ending", "title": "Zakonczenie: wygrana"},
    ]
    return doc


def _narrative(doc):
    # Szablon QD: DAG dialogow, wybor niewidoczny sledzony zmienna,
    # QTE z fail-forward, dwa zakonczenia, brak game over.
    doc["variables"] = [{"id": "zaufanie", "type": "int", "initial": 0},
                        {"id": "odwaga", "type": "bool", "initial": False}]
    doc["logic_nodes"] = [
        {"id": "qte-ucieczka", "kind": "qte",
         "params": {"window_ms": 3000, "hold_alternative": True}},
        {"id": "haptyka-serca", "kind": "haptics",
         "params": {"pattern": "heartbeat", "stress_param": "zaufanie"}},
    ]
    doc["scenes"] = [
        _menu("rozdzial1"),
        {"id": "rozdzial1", "kind": "dialogue", "title": "Rozdzial 1: Spotkanie",
         "description": "Pierwsza rozmowa. Gra pamieta, jak ja prowadzisz.",
         "assets": ["tlo", "bohater"],
         "choices": [
             {"id": "szczerze", "label": "Mowisz szczerze", "target": "rozdzial2"},
             {"id": "wymijajaco", "label": "Odpowiadasz wymijajaco",
              "target": "rozdzial2"},
             {"id": "milczenie", "label": "Milczysz", "target": "rozdzial2",
              "invisible": True, "condition": "zaufanie >= 0"}]},
        {"id": "rozdzial2", "kind": "dialogue", "title": "Rozdzial 2: Decyzja",
         "description": "Wybierz droge. Kazda prowadzi dalej.",
         "assets": ["tlo", "bohater"], "logic": ["haptyka-serca"],
         "choices": [
             {"id": "ucieczka", "label": "Uciekasz", "target": "qte-scena"},
             {"id": "zostajesz", "label": "Zostajesz", "target": "ending-zostajesz",
              "condition": "odwaga == true"},
             {"id": "negocjacje", "label": "Negocjujesz", "target": "ending-ugoda"}]},
        {"id": "qte-scena", "kind": "cutscene", "title": "Ucieczka (QTE)",
         "description": "QTE: porazka zmienia scene, nie konczy gry.",
         "assets": ["tlo", "bohater"], "logic": ["qte-ucieczka"],
         "fail_forward": "po-ucieczce", "next": "ending-wolnosc"},
        {"id": "po-ucieczce", "kind": "dialogue", "title": "Po ucieczce",
         "description": "Nie udalo sie, ale historia toczy sie dalej.",
         "next": "ending-ugoda"},
        {"id": "ending-wolnosc", "kind": "ending", "title": "Zakonczenie: wolnosc"},
        {"id": "ending-zostajesz", "kind": "ending", "title": "Zakonczenie: zostajesz"},
        {"id": "ending-ugoda", "kind": "ending", "title": "Zakonczenie: ugoda"},
    ]
    return doc


_BUILDERS = {"runner": _runner, "platformer2d": _platformer,
             "puzzle": _puzzle, "narrative": _narrative}


def create_project(title, archetype="narrative", style="noir",
                   tier="tier1_2d"):
    if archetype not in ARCHETYPES:
        raise ValueError(f"nieznany archetyp {archetype!r}, dozwolone: {ARCHETYPES}")
    if tier not in TIERS:
        raise ValueError(f"nieznany tier {tier!r}, dozwolone: {TIERS}")
    if not title.strip():
        raise ValueError("title jest wymagany")
    return _BUILDERS[archetype](_base(title.strip(), archetype, style, tier))


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", required=True)
    parser.add_argument("--archetype", default="narrative", choices=ARCHETYPES)
    parser.add_argument("--style", default="noir")
    parser.add_argument("--tier", default="tier1_2d", choices=TIERS)
    args = parser.parse_args(argv[1:])
    doc = create_project(args.title, args.archetype, args.style, args.tier)
    print(json.dumps(doc, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
