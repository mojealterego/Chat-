#!/usr/bin/env python3
"""Walidator JSON IR App Buildera (czysty stdlib, bez zaleznosci).

Analogiczny do gamebuilder/validator.py. Sprawdza:
- strukture wg schema/app-ir.schema.json (podzbior regul recznie),
- unikalnosc id ekranow/komponentow/akcji/modeli danych,
- osiagalnosc ekranow z ekranu startowego (nawigacja + zakladki),
- martwe akcje (akcja bez celu i bez efektu) i akcje do nieistniejacych
  ekranow/modeli,
- formularze: pola wymagane maja walidacje, akcja submit istnieje,
- uprawnienia minimalne: kazde zadeklarowane uprawnienie musi byc
  uzasadnione komponentem/akcja, ktora go wymaga; uprawnienia
  niebezpieczne (kamera, mikrofon, lokalizacja, kontakty, SMS)
  wymagaja uzasadnienia tekstowego (rationale),
- AI policy: ekran/komponent generujacy tresc AI wymaga oznaczenia
  (ai_disclosure) i akcji zgłaszania (report), asset AI wymaga
  wpisu provenance,
- dane: komponenty list/detail/form odwolują sie do zadeklarowanych
  modeli, pola istnieja w modelu.

Uzycie: python3 validator.py <aplikacja.json> [--json]
Kod wyjscia: 0 ok, 1 bledy, 2 nie da sie wczytac.
"""
import json
import re
import sys
from collections import deque

SCREEN_KINDS = {"list", "detail", "form", "dashboard", "chat", "gallery",
                "settings", "custom"}
COMPONENT_KINDS = {"list", "detail", "form", "chart", "chat", "gallery",
                   "text", "image", "button", "search", "map", "webview"}
ACTION_KINDS = {"navigate", "submit", "save", "delete", "share", "report",
                "ai_generate", "open_url", "custom"}
# Uprawnienie -> komponenty/akcje, ktore moga je uzasadnic.
PERMISSION_JUSTIFIERS = {
    "internet": {"chat", "webview", "ai_generate", "open_url", "share"},
    "camera": {"gallery", "image"},
    "microphone": {"chat"},
    "location": {"map"},
    "contacts": {"chat", "share"},
    "notifications": {"chat"},
    "storage": {"gallery", "image", "save"},
    "sms": {"chat"},
}
DANGEROUS = {"camera", "microphone", "location", "contacts", "sms"}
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
    for field in ("ir_version", "app", "start_screen", "screens"):
        if field not in doc:
            rep.error(f"brak wymaganego pola: {field}")
    if rep.errors:
        return rep
    if not re.match(r"^1\.[0-9]+$", str(doc["ir_version"])):
        rep.error(f"nieobslugiwana wersja JSON IR: {doc['ir_version']!r} (oczekiwana 1.x)")
    app = doc["app"] if isinstance(doc["app"], dict) else {}
    for field in ("id", "title", "archetype"):
        if field not in app:
            rep.error(f"app: brak pola {field}")

    screens = _check_ids(doc.get("screens") or [], "ekran", rep)
    models = _check_ids(doc.get("data_models") or [], "model danych", rep)
    if doc["start_screen"] not in screens:
        rep.error(f"start_screen {doc['start_screen']!r} nie istnieje")
        return rep

    model_fields = {}
    for mid, m in models.items():
        fields = _check_ids(m.get("fields") or [], f"model {mid} pole", rep)
        model_fields[mid] = set(fields)
        if not fields:
            rep.error(f"model {mid}: brak pol")

    used_kinds = set()          # rodzaje komponentow/akcji w aplikacji
    edges = {sid: set() for sid in screens}
    ai_screens = set()

    for sid, s in screens.items():
        kind = s.get("kind")
        if kind not in SCREEN_KINDS:
            rep.error(f"ekran {sid}: nieznany rodzaj {kind!r}")
        comps = _check_ids(s.get("components") or [], f"ekran {sid} komponent", rep)
        actions = _check_ids(s.get("actions") or [], f"ekran {sid} akcja", rep)
        for cid, c in comps.items():
            ck = c.get("kind")
            if ck not in COMPONENT_KINDS:
                rep.error(f"ekran {sid} komponent {cid}: nieznany rodzaj {ck!r}")
                continue
            used_kinds.add(ck)
            model = c.get("model")
            if ck in ("list", "detail", "form", "gallery", "chart"):
                if model not in models:
                    rep.error(f"ekran {sid} komponent {cid}: model {model!r} nie istnieje")
                else:
                    for f in c.get("fields") or []:
                        if f not in model_fields[model]:
                            rep.error(f"ekran {sid} komponent {cid}: pole {f!r} "
                                      f"nie istnieje w modelu {model}")
            if ck == "form":
                for f in c.get("form_fields") or []:
                    if f.get("required") and not f.get("validation"):
                        rep.error(f"ekran {sid} formularz {cid}: pole wymagane "
                                  f"{f.get('id')!r} bez walidacji")
                if not any(a.get("kind") == "submit" for a in actions.values()):
                    rep.error(f"ekran {sid}: formularz {cid} bez akcji submit")
            if c.get("generated_ai"):
                ai_screens.add(sid)
        for aid, a in actions.items():
            ak = a.get("kind")
            if ak not in ACTION_KINDS:
                rep.error(f"ekran {sid} akcja {aid}: nieznany rodzaj {ak!r}")
                continue
            used_kinds.add(ak)
            target = a.get("target")
            if ak == "navigate":
                if target not in screens:
                    rep.error(f"ekran {sid} akcja {aid}: cel nawigacji {target!r} nie istnieje")
                else:
                    edges[sid].add(target)
            elif ak in ("submit", "save", "delete"):
                if a.get("model") not in models:
                    rep.error(f"ekran {sid} akcja {aid}: model {a.get('model')!r} nie istnieje")
                if target:
                    if target not in screens:
                        rep.error(f"ekran {sid} akcja {aid}: cel {target!r} nie istnieje")
                    else:
                        edges[sid].add(target)
            elif ak == "ai_generate":
                ai_screens.add(sid)
            if ak == "custom" and not a.get("effect"):
                rep.error(f"ekran {sid} akcja {aid}: martwa akcja (custom bez efektu)")
            if ak not in ("navigate", "submit", "save", "delete", "ai_generate",
                          "report", "share", "open_url", "custom"):
                rep.error(f"ekran {sid} akcja {aid}: martwa akcja")

    # Zakladki / dolna nawigacja = krawedzie ze startu.
    for tab in doc.get("tabs") or []:
        if tab not in screens:
            rep.error(f"zakladka {tab!r} nie istnieje")
        else:
            edges[doc["start_screen"]].add(tab)

    # Osiagalnosc ekranow.
    seen = {doc["start_screen"]}
    queue = deque([doc["start_screen"]])
    while queue:
        cur = queue.popleft()
        for nxt in edges.get(cur, ()):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    for sid in screens:
        if sid not in seen:
            rep.error(f"ekran {sid}: nieosiagalny z ekranu startowego")

    # Uprawnienia minimalne.
    for perm in doc.get("permissions") or []:
        if not isinstance(perm, dict) or "name" not in perm:
            rep.error(f"uprawnienie bez nazwy: {perm!r}")
            continue
        name = perm["name"]
        justifiers = PERMISSION_JUSTIFIERS.get(name)
        if justifiers is None:
            rep.error(f"uprawnienie {name!r}: nieznane (spoza katalogu minimalnego)")
            continue
        if not (justifiers & used_kinds):
            rep.error(f"uprawnienie {name}: nieuzasadnione zadnym komponentem/akcja "
                      f"(minimalnosc uprawnien)")
        if name in DANGEROUS and not perm.get("rationale"):
            rep.error(f"uprawnienie {name}: niebezpieczne, wymaga rationale")

    # AI policy: oznaczenie + zgłaszanie na ekranach z trescia AI.
    policy = doc.get("ai_policy") or {}
    if ai_screens:
        if not policy.get("disclosure"):
            rep.error("AI policy: tresc AI bez oznaczenia (ai_policy.disclosure)")
        if not policy.get("report_action"):
            rep.error("AI policy: tresc AI bez akcji zgłaszania (ai_policy.report_action)")
    provenance = {p.get("asset") for p in (doc.get("provenance") or {}).get("ai_assets") or []}
    for asset in doc.get("assets") or []:
        if asset.get("origin") == "generated_ai" and asset.get("id") not in provenance:
            rep.error(f"asset {asset.get('id')!r}: generated_ai bez wpisu provenance")
        if asset.get("origin") == "licensed" and not asset.get("license"):
            rep.error(f"asset {asset.get('id')!r}: licensed bez nazwy licencji")

    return rep


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    try:
        doc = json.loads(open(argv[1], encoding="utf-8").read())
    except Exception as exc:  # noqa: BLE001
        print(f"BLAD WCZYTANIA: {exc}")
        return 2
    rep = validate(doc)
    if "--json" in argv:
        print(json.dumps({"ok": rep.ok, "errors": rep.errors,
                          "warnings": rep.warnings}, ensure_ascii=False, indent=2))
    else:
        for e in rep.errors:
            print(f"BLAD: {e}")
        for w in rep.warnings:
            print(f"OSTRZEZENIE: {w}")
        print("WYNIK: OK" if rep.ok else f"WYNIK: {len(rep.errors)} bledow")
    return 0 if rep.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
