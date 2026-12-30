#!/usr/bin/env python3
"""16-sekcyjne GDD Game Buildera: generator szkieletu z briefu + walidator.

Kod wlasny, czysty stdlib. Dyscyplina 16 sekcji i bramek wzorowana na
dokumentach projektowych (OMNI-FORGE / walker), tresc sekcji piszemy sami.
Kazda sekcja ma status todo/draft/approved; generator wypelnia szkielet
z briefu (status draft), reszta czeka na czlowieka/agenta (todo).
Zatwierdzenie sekcji (approved) to bramka czlowieka — generator nigdy
sam nie zatwierdza.

Uzycie:
  python3 gdd.py nowy --title "Latarnia" --archetype narrative \
      --style noir --tier tier1_2d --brief "Krotki opis gry" > gdd.json
  python3 gdd.py sprawdz gdd.json
"""
import argparse
import json
import re
import sys

ARCHETYPES = ("runner", "platformer2d", "puzzle", "narrative")
TIERS = ("tier1_2d", "tier2_3d", "tier3_aa", "tier4_aaa")

# (id, tytul, pytania kontrolne sekcji)
SECTIONS = [
    ("wizja", "Wizja i obietnica gry",
     ["Jedno zdanie: co gracz robi i co czuje?",
      "Czym gra rozni sie od podobnych tytulow?"]),
    ("odbiorcy", "Odbiorcy i platforma",
     ["Dla kogo (wiek, doswiadczenie)?",
      "Telefon, web czy desktop; sesja ile minut?"]),
    ("filary", "Filary rozgrywki",
     ["3-5 filarow, kazdy weryfikowalny w prototypie.",
      "Co swiadomie wycinamy (scopecheck)?"]),
    ("mechaniki", "Mechaniki podstawowe",
     ["Petla rozgrywki krok po kroku.",
      "Warunki wygranej, porazki i fail-forward."]),
    ("sterowanie", "Sterowanie i ergonomia",
     ["Dotyk, klawiatura, pad — mapowanie akcji.",
      "Jedna reka? Rozmiar celow dotykowych?"]),
    ("struktura", "Struktura gry i graf scen",
     ["Graf scen JSON IR: start, rozgalezienia, zakonczenia.",
      "Czy graf narracyjny jest DAG bez slepych uliczek?"]),
    ("poziomy", "Poziomy / rozdzialy",
     ["Lista poziomow lub rozdzialow z celem kazdego.",
      "Krzywa trudnosci i tempo wprowadzania mechanik."]),
    ("postacie", "Postacie i swiat",
     ["Bohater, antagonisci, swiadkowie — role, nie biografie.",
      "Zasady swiata, ktorych gra nie lamie."]),
    ("narracja", "Narracja i dialogi",
     ["Wybory jawne i niewidoczne (sledzone zmienne stanu).",
      "Kazdy wybor zmienia cos w stanie gry albo wycinamy."]),
    ("qte", "QTE i interakcje specjalne",
     ["Kazde QTE ma sciezke porazki (fail-forward), nie game over.",
      "Okno czasowe i alternatywa dostepnosci (przytrzymaj)."]),
    ("grafika", "Grafika i kierunek artystyczny",
     ["Styl, paleta, placeholder-first przy koszcie 0 zl.",
      "Budzety assetow na scene wg tieru (walidator QD)."]),
    ("audio", "Audio: muzyka, SFX, dubbing",
     ["Zrodla dzwieku i licencje; dubbing tylko ze zgodami.",
      "Normalizacja tekstu PL przed TTS."]),
    ("ekonomia", "Ekonomia i monetyzacja",
     ["Waluty, ceny, zrodla i ujscia — bez petli nieskonczonych.",
      "Reklamy/IAP tylko wezly BYOK, confirmOverUsd."]),
    ("technologia", "Technologia i eksport",
     ["Silnik docelowy (MVP: Godot), JSON IR jako kontrakt.",
      "Budzety: rozmiar paczki, FPS, RAM, 16 KB page size."]),
    ("dostepnosc", "Dostepnosc i bezpieczenstwo tresci",
     ["Napisy, daltonizm, tryb przytrzymaj zamiast klikaj.",
      "Oznaczenie tresci AI, zglaszanie, filtry (Play policy)."]),
    ("qa_wydanie", "Ryzyka, QA i bramka wydania",
     ["Failmodes: co moze pojsc zle i jak to wykrywamy.",
      "Playtest, provenance assetow, checklista wydania."]),
]
SECTION_IDS = [s[0] for s in SECTIONS]


def slugify(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug or "gra"


def generate_gdd(title, archetype="narrative", style="", tier="tier1_2d",
                 brief="", language="pl", project_id=None):
    """Szkielet GDD z briefu. Sekcje z trescia z briefu: draft, reszta todo."""
    if archetype not in ARCHETYPES:
        raise ValueError(f"nieznany archetyp {archetype!r}, dozwolone: {ARCHETYPES}")
    if tier not in TIERS:
        raise ValueError(f"nieznany tier {tier!r}, dozwolone: {TIERS}")
    if not title.strip():
        raise ValueError("title jest wymagany")
    seeds = {
        "wizja": brief.strip(),
        "odbiorcy": f"Platforma docelowa wg tieru {tier}; jezyk: {language}.",
        "filary": f"Archetyp: {archetype}" + (f", styl: {style}." if style else "."),
        "technologia": "JSON IR jako wspolny format; eksport MVP: Godot; "
                       "placeholder-first, koszt startu 0 zl.",
        "qa_wydanie": "Walidator JSON IR + walidatory QD musza przejsc "
                      "przed eksportem; provenance kazdego assetu AI.",
    }
    sections = []
    for sid, stitle, checks in SECTIONS:
        content = seeds.get(sid, "")
        sections.append({
            "id": sid,
            "title": stitle,
            "status": "draft" if content else "todo",
            "content": content,
            "checks": checks,
        })
    return {
        "gdd_version": "1.0",
        "project": {
            "id": project_id or slugify(title),
            "title": title.strip(),
            "archetype": archetype,
            "style": style,
            "tier": tier,
            "language": language,
        },
        "brief": brief.strip(),
        "sections": sections,
    }


def validate_gdd(doc):
    """Zwraca (errors, warnings). Kompletnosc: dokladnie 16 znanych sekcji
    w kolejnosci, statusy poprawne, approved wymaga tresci."""
    errors, warnings = [], []
    if not isinstance(doc, dict):
        return ["dokument GDD nie jest obiektem JSON"], []
    if not re.match(r"^1\.[0-9]+$", str(doc.get("gdd_version", ""))):
        errors.append(f"nieobslugiwana wersja GDD: {doc.get('gdd_version')!r}")
    project = doc.get("project", {})
    if project.get("archetype") not in ARCHETYPES:
        errors.append(f"project.archetype nieznany: {project.get('archetype')!r}")
    if project.get("tier") not in TIERS:
        errors.append(f"project.tier nieznany: {project.get('tier')!r}")
    sections = doc.get("sections")
    if not isinstance(sections, list):
        return errors + ["sections musi byc lista"], warnings
    ids = [s.get("id") for s in sections if isinstance(s, dict)]
    if ids != SECTION_IDS:
        errors.append(
            "sekcje GDD musza byc dokladnie 16 znanymi sekcjami w kolejnosci; "
            f"brakuje: {[i for i in SECTION_IDS if i not in ids]}, "
            f"nadmiarowe: {[i for i in ids if i not in SECTION_IDS]}")
    for s in sections:
        if not isinstance(s, dict):
            errors.append(f"sekcja nie jest obiektem: {s!r}")
            continue
        if s.get("status") not in ("todo", "draft", "approved"):
            errors.append(f"sekcja {s.get('id')}: nieznany status {s.get('status')!r}")
        if s.get("status") == "approved" and not str(s.get("content", "")).strip():
            errors.append(f"sekcja {s.get('id')}: approved bez tresci")
        if s.get("status") == "todo":
            warnings.append(f"sekcja {s.get('id')}: todo (do uzupelnienia)")
    return errors, warnings


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_new = sub.add_parser("nowy", help="generuj szkielet GDD z briefu")
    p_new.add_argument("--title", required=True)
    p_new.add_argument("--archetype", default="narrative", choices=ARCHETYPES)
    p_new.add_argument("--style", default="")
    p_new.add_argument("--tier", default="tier1_2d", choices=TIERS)
    p_new.add_argument("--brief", default="")
    p_new.add_argument("--language", default="pl")
    p_check = sub.add_parser("sprawdz", help="waliduj plik GDD")
    p_check.add_argument("path")
    args = parser.parse_args(argv[1:])
    if args.cmd == "nowy":
        doc = generate_gdd(args.title, args.archetype, args.style,
                           args.tier, args.brief, args.language)
        print(json.dumps(doc, ensure_ascii=False, indent=2))
        return 0
    try:
        with open(args.path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"BLAD WCZYTANIA: {exc}")
        return 2
    errors, warnings = validate_gdd(doc)
    for w in warnings:
        print(f"OSTRZEZENIE: {w}")
    for e in errors:
        print(f"BLAD: {e}")
    print("WYNIK: " + ("OK" if not errors else f"{len(errors)} bledow"))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
