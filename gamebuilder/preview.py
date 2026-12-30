#!/usr/bin/env python3
"""Interpreter JSON IR — Sandbox Preview (punkt 6 planu MVP).

Grywalny podglad projektu bez silnika: sceny, wybory z warunkami,
zmienne i efekty (`set`), QTE fail-forward, wybory niewidoczne QD.
Czysta logika (stdlib), ta sama semantyka co ekran podgladu w
aplikacji Android i docelowo osadzony Godot jako interpreter
deklaratywnego JSON IR (zgodnosc z zakazem DCL Google Play: zadnego
pobierania kodu .so/DEX, tylko dane interpretowane w aplikacji).

Warunki wyborow parsuje wlasny, bezpieczny parser (bez eval):
identyfikatory zmiennych, true/false, liczby, napisy w cudzyslowie,
porownania == != >= <= > <, and/or/not i nawiasy.

Efekty `set` (na wyborze i przy wejsciu do sceny):
  {"klucz": true}            — przypisanie wartosci
  {"monety": {"add": 3}}     — dodanie do liczby
  {"drzwi": {"toggle": true}} — negacja bool

QTE: scena z wezlem logiki qte; sukces prowadzi do `next`,
porazka do `fail_forward` (QD: porazka zmienia historie, nie
konczy gry). Wybor niewidoczny: nie pokazuje sie graczowi; gdy
zaden wybor widoczny nie jest dostepny, a warunek niewidocznego
jest spelniony, interpreter podaza nim automatycznie (wybor
organiczny), z limitem krokow przeciw petlom.

Uzycie CLI (playtest skryptowy):
  python3 preview.py <projekt.json> --choices graj,wez-klucz,drzwi
  python3 preview.py <projekt.json> --choices graj --qte fail
Kod wyjscia: 0 = dotarto do zakonczenia, 1 = gra niedokonczona
albo blad wyboru, 2 = nie da sie wczytac projektu.
"""
import argparse
import json
import re
import sys

MAX_AUTO_STEPS = 100


class PreviewError(Exception):
    pass


# --- Bezpieczny ewaluator warunkow -------------------------------------

_TOKEN_RE = re.compile(
    r'\s*(?:(?P<op>==|!=|>=|<=|>|<|\(|\))'
    r'|(?P<num>-?\d+(?:\.\d+)?)'
    r'|(?P<str>"[^"]*"|\'[^\']*\')'
    r'|(?P<ident>[a-z][a-z0-9_]*))')


def _tokenize(cond):
    tokens, pos = [], 0
    while pos < len(cond):
        if cond[pos].isspace():
            pos += 1
            continue
        m = _TOKEN_RE.match(cond, pos)
        if not m or m.end() == pos:
            raise PreviewError(f"warunek: nieoczekiwany znak {cond[pos]!r} "
                               f"w {cond!r}")
        pos = m.end()
        kind = m.lastgroup
        tokens.append((kind, m.group(kind)))
    return tokens


class _Parser:
    def __init__(self, tokens, variables, cond):
        self.tokens, self.pos = tokens, 0
        self.variables, self.cond = variables, cond

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def take(self, value=None):
        kind, val = self.peek()
        if value is not None and val != value:
            raise PreviewError(f"warunek {self.cond!r}: oczekiwano {value!r}, "
                               f"jest {val!r}")
        self.pos += 1
        return kind, val

    def parse(self):
        value = self.parse_or()
        if self.pos != len(self.tokens):
            raise PreviewError(f"warunek {self.cond!r}: nadmiarowe tokeny")
        return bool(value)

    def parse_or(self):
        value = self.parse_and()
        while self.peek() == ("ident", "or"):
            self.take()
            value = bool(value) or bool(self.parse_and())
        return value

    def parse_and(self):
        value = self.parse_not()
        while self.peek() == ("ident", "and"):
            self.take()
            value = bool(value) and bool(self.parse_not())
        return value

    def parse_not(self):
        if self.peek() == ("ident", "not"):
            self.take()
            return not self.parse_not()
        return self.parse_comparison()

    def parse_comparison(self):
        left = self.parse_atom()
        kind, val = self.peek()
        if kind == "op" and val in ("==", "!=", ">=", "<=", ">", "<"):
            self.take()
            right = self.parse_atom()
            try:
                return {"==": left == right, "!=": left != right,
                        ">=": left >= right, "<=": left <= right,
                        ">": left > right, "<": left < right}[val]
            except TypeError:
                raise PreviewError(
                    f"warunek {self.cond!r}: nieporownywalne typy "
                    f"{left!r} {val} {right!r}")
        return left

    def parse_atom(self):
        kind, val = self.take()
        if kind == "op" and val == "(":
            value = self.parse_or()
            self.take(")")
            return value
        if kind == "num":
            return float(val) if "." in val else int(val)
        if kind == "str":
            return val[1:-1]
        if kind == "ident":
            if val == "true":
                return True
            if val == "false":
                return False
            if val in self.variables:
                return self.variables[val]
            raise PreviewError(f"warunek {self.cond!r}: nieznana zmienna {val!r}")
        raise PreviewError(f"warunek {self.cond!r}: nieoczekiwany token {val!r}")


def evaluate_condition(cond, variables):
    """Pusty warunek = prawda. Bez eval, tylko parser powyzej."""
    if not cond:
        return True
    return _Parser(_tokenize(cond), variables, cond).parse()


# --- Sesja podgladu ------------------------------------------------------

class PreviewSession:
    """Jedna rozgrywka projektu JSON IR w podgladzie."""

    def __init__(self, doc):
        self.doc = doc
        self.scenes = {s["id"]: s for s in doc.get("scenes", [])}
        self.logic = {n["id"]: n for n in doc.get("logic_nodes", [])}
        self.variables = {v["id"]: v.get("initial")
                          for v in doc.get("variables", [])}
        self.history = []          # id odwiedzonych scen, w kolejnosci
        self.transcript = []       # wpisy playtestu (tekst)
        self.finished = False
        self.current = None
        self._enter(doc["start_scene"])

    # -- wnetrze --
    def _apply_effects(self, effects, where):
        for var, value in (effects or {}).items():
            if var not in self.variables:
                raise PreviewError(f"{where}: efekt set na niezadeklarowanej "
                                   f"zmiennej {var!r}")
            if isinstance(value, dict) and "add" in value:
                cur = self.variables[var]
                if not isinstance(cur, (int, float)) or isinstance(cur, bool):
                    raise PreviewError(f"{where}: add na zmiennej nieliczbowej "
                                       f"{var!r}")
                self.variables[var] = cur + value["add"]
            elif isinstance(value, dict) and value.get("toggle"):
                self.variables[var] = not self.variables[var]
            else:
                self.variables[var] = value

    def _enter(self, scene_id, auto_steps=0):
        if auto_steps > MAX_AUTO_STEPS:
            raise PreviewError("za duzo automatycznych przejsc "
                               "(petla wyborow niewidocznych?)")
        scene = self.scenes.get(scene_id)
        if scene is None:
            raise PreviewError(f"brak sceny {scene_id!r}")
        self.current = scene
        self.history.append(scene_id)
        self._apply_effects(scene.get("set"), f"scena {scene_id}")
        self.transcript.append(
            f"[{scene.get('kind')}] {scene_id}: {scene.get('title', '')}")
        if scene.get("kind") == "ending":
            self.finished = True
            return
        # Wybor organiczny: brak dostepnego wyboru widocznego i brak
        # next/QTE -> podazaj spelnionym wyborem niewidocznym.
        if (not self.available_choices() and not scene.get("next")
                and not self.has_qte()):
            for choice in scene.get("choices", []):
                if choice.get("invisible") and evaluate_condition(
                        choice.get("condition"), self.variables):
                    self.transcript.append(
                        f"  (wybor niewidoczny: {choice['id']})")
                    self._apply_effects(choice.get("set"),
                                        f"wybor {choice['id']}")
                    self._enter(choice["target"], auto_steps + 1)
                    return

    # -- API gracza --
    def scene(self):
        return self.current

    def has_qte(self):
        return any(self.logic.get(ref, {}).get("kind") == "qte"
                   for ref in self.current.get("logic", []))

    def qte_window_ms(self):
        for ref in self.current.get("logic", []):
            node = self.logic.get(ref, {})
            if node.get("kind") == "qte":
                return node.get("params", {}).get("window_ms")
        return None

    def available_choices(self):
        """Widoczne wybory, ktorych warunek jest spelniony."""
        if self.finished:
            return []
        return [c for c in self.current.get("choices", [])
                if not c.get("invisible")
                and evaluate_condition(c.get("condition"), self.variables)]

    def choose(self, choice_id):
        if self.finished:
            raise PreviewError("gra zakonczona, nie ma wyborow")
        for choice in self.available_choices():
            if choice["id"] == choice_id:
                self.transcript.append(f"  > {choice['label']} ({choice_id})")
                self._apply_effects(choice.get("set"), f"wybor {choice_id}")
                self._enter(choice["target"])
                return self.current
        raise PreviewError(
            f"wybor {choice_id!r} niedostepny w scenie "
            f"{self.current['id']!r} (dostepne: "
            f"{[c['id'] for c in self.available_choices()]})")

    def advance(self):
        """Przejscie liniowe `next` (cutscene/dialogue bez wyborow)."""
        if self.finished:
            raise PreviewError("gra zakonczona")
        nxt = self.current.get("next")
        if not nxt:
            raise PreviewError(f"scena {self.current['id']!r} nie ma next")
        self.transcript.append("  > dalej")
        self._enter(nxt)
        return self.current

    def qte(self, success):
        """Rozstrzygniecie QTE: sukces -> next, porazka -> fail_forward."""
        if not self.has_qte():
            raise PreviewError(f"scena {self.current['id']!r} nie ma QTE")
        if success:
            target = self.current.get("next")
            if not target:
                raise PreviewError("QTE bez next na sukces")
            self.transcript.append("  > QTE: sukces")
        else:
            target = self.current.get("fail_forward")
            if not target:
                raise PreviewError("QTE bez fail_forward (QD wymaga sciezki "
                                   "porazki)")
            self.transcript.append("  > QTE: porazka (fail-forward)")
        self._enter(target)
        return self.current

    def snapshot(self):
        return {"scene": self.current["id"],
                "variables": dict(self.variables),
                "history": list(self.history),
                "finished": self.finished}

    def restore(self, snap):
        self.variables = dict(snap["variables"])
        self.history = list(snap["history"])
        self.finished = snap["finished"]
        self.current = self.scenes[snap["scene"]]
        return self.current


def play_script(doc, steps):
    """Playtest skryptowy: kroki to id wyborow, 'dalej',
    'qte:success' albo 'qte:fail'. Zwraca sesje."""
    session = PreviewSession(doc)
    for step in steps:
        if session.finished:
            break
        if step == "dalej":
            session.advance()
        elif step == "qte:success":
            session.qte(True)
        elif step == "qte:fail":
            session.qte(False)
        else:
            session.choose(step)
    return session


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project")
    parser.add_argument("--choices", default="",
                        help="kroki po przecinku: id wyboru, dalej, "
                             "qte:success, qte:fail")
    args = parser.parse_args(argv)
    try:
        with open(args.project, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"BLAD wczytania: {exc}", file=sys.stderr)
        return 2
    steps = [s.strip() for s in args.choices.split(",") if s.strip()]
    try:
        session = play_script(doc, steps)
    except PreviewError as exc:
        print(f"BLAD podgladu: {exc}", file=sys.stderr)
        return 1
    for line in session.transcript:
        print(line)
    print(f"Zmienne: {session.variables}")
    if session.finished:
        print(f"WYNIK: zakonczenie {session.current['id']}")
        return 0
    print("WYNIK: gra niedokonczona; dostepne wybory: "
          f"{[c['id'] for c in session.available_choices()]}"
          + ("; QTE" if session.has_qte() else "")
          + ("; dalej" if session.current.get("next") else ""))
    return 1


if __name__ == "__main__":
    sys.exit(main())
