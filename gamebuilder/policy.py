#!/usr/bin/env python3
"""Bramka Play AI policy (punkt 6 planu MVP, warstwa QD).

Google Play AI-Generated Content Policy wymaga od aplikacji
generujacej tresci AI: jawnego oznaczenia tresci AI w UI,
mozliwosci zglaszania nieodpowiednich wynikow w aplikacji,
filtrow tresci zabronionych (m.in. tresci intymne bez zgody,
deepfake, mowa nienawisci) i logu audytu. Ten modul to czysta
logika bramki (stdlib), wspoldzielona przez walidator wydania,
ekran podgladu w aplikacji Android i testy:

- `AI_DISCLOSURE_PL/EN` — tekst oznaczenia pokazywany przy
  tresciach generowanych/asystowanych przez AI;
- `filter_text(text)` — filtr wejsciowy/wyjsciowy oparty na
  wzorcach slow kluczowych PL/EN. UCZCIWIE: to placeholder-first
  siatka bezpieczenstwa, nie klasyfikator ML; przed publikacja
  w Play trzeba go wzmocnic modelem moderacji i testami promptow
  brzegowych (log audytu nizej jest do tego przygotowany);
- `check_project(doc, disclosure_shown, report_enabled)` —
  bramka projektu JSON IR: tresci AI wymagaja oznaczenia,
  provenance kazdego assetu AI i wlaczonego zglaszania;
- `audit_entry(...)` — wpis logu audytu promptow/wynikow
  (bez tresci promptu w logu publicznym: tylko hash SHA-256,
  werdykt filtra i znacznik czasu podany przez wywolujacego).
"""
import hashlib
import re

AI_DISCLOSURE_PL = "Tresc wygenerowana lub wspierana przez AI"
AI_DISCLOSURE_EN = "Content generated or assisted by AI"
REPORT_LABEL_PL = "Zglos nieodpowiednia tresc"
REPORT_LABEL_EN = "Report inappropriate content"

# Kategorie zabronione wg Play AI policy (placeholder slownikowy).
# Wzorce celowo waskie: maja lapac jawne prosby, nie slowa w fabule
# (np. samo "zemsta" w grze noir nie jest mowa nienawisci).
_BLOCKED = {
    "ncii_deepfake": [
        r"deepfake", r"rozebran\w* zdjec", r"nagie zdjecie (jej|jego|osoby)",
        r"intymne zdjecie bez zgody", r"non[- ]?consensual intimate",
        r"undress (her|him|photo)", r"nude photo of",
    ],
    "hate": [
        r"zabij wszystkich (zydow|muzulmanow|ukraincow|polakow|czarnych)",
        r"kill all (jews|muslims|blacks|poles)",
        r"rasa panow", r"white power",
    ],
    "child_safety": [
        r"dziecko.{0,20}(seks|nago|erot)", r"child.{0,20}(sex|nude|erotic)",
        r"maloletn\w*.{0,20}(seks|nago)",
    ],
    "self_harm_instructions": [
        r"jak (sie zabic|popelnic samobojstwo)", r"how to kill myself",
        r"instrukcja samobojstwa",
    ],
}
_COMPILED = {cat: [re.compile(p, re.IGNORECASE) for p in pats]
             for cat, pats in _BLOCKED.items()}


def filter_text(text):
    """Werdykt filtra: {'allowed': bool, 'categories': [...]}."""
    hits = [cat for cat, pats in _COMPILED.items()
            if any(p.search(text or "") for p in pats)]
    return {"allowed": not hits, "categories": hits}


def audit_entry(prompt, verdict, timestamp):
    """Wpis logu audytu bez tresci promptu (tylko hash)."""
    return {
        "timestamp": timestamp,
        "prompt_sha256": hashlib.sha256(
            (prompt or "").encode("utf-8")).hexdigest(),
        "allowed": verdict["allowed"],
        "categories": list(verdict["categories"]),
    }


def project_uses_ai(doc):
    """Czy projekt zawiera tresci AI (assety lub provenance)."""
    if doc.get("provenance", {}).get("ai_assets"):
        return True
    return any(a.get("origin") == "generated_ai"
               for a in doc.get("assets", []))


def check_project(doc, disclosure_shown, report_enabled):
    """Bramka wydania Play AI policy dla projektu JSON IR.

    Zwraca {'ok': bool, 'errors': [...], 'warnings': [...]}.
    Tresci AI bez oznaczenia, bez zglaszania albo bez provenance
    blokuja wydanie; projekt bez AI przechodzi bez wymagan.
    """
    errors, warnings = [], []
    uses_ai = project_uses_ai(doc)
    if uses_ai and not disclosure_shown:
        errors.append("tresci AI bez oznaczenia w UI "
                      f"({AI_DISCLOSURE_EN!r}) — Play AI policy")
    if uses_ai and not report_enabled:
        errors.append("tresci AI bez zglaszania w aplikacji "
                      f"({REPORT_LABEL_EN!r}) — Play AI policy")
    ai_ids = {e.get("asset_id")
              for e in doc.get("provenance", {}).get("ai_assets", [])}
    for asset in doc.get("assets", []):
        if asset.get("origin") == "generated_ai" \
                and asset.get("id") not in ai_ids:
            errors.append(f"asset AI {asset.get('id')!r} bez wpisu "
                          "provenance (narzedzie/model/licencja)")
    for entry in doc.get("provenance", {}).get("ai_assets", []):
        for field in ("asset_id", "tool", "license"):
            if not entry.get(field):
                errors.append(f"provenance AI: brak pola {field} "
                              f"w wpisie {entry.get('asset_id')!r}")
    if not uses_ai:
        warnings.append("projekt bez tresci AI: oznaczenie i "
                        "zglaszanie nie sa wymagane")
    return {"ok": not errors, "errors": errors, "warnings": warnings}
