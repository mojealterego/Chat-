"""Katalog tekstow PL/EN Chat+ (kod wlasny, stdlib).

Jeden katalog dla wszystkich modulow: etykiety nawigacji, akcje
wspolne, ekran Ustawienia i opisy dostepnosci (contentDescription
dla TalkBack). Zasady:
- PL jest jezykiem zrodlowym i fallbackiem; brak klucza w EN
  zwraca tekst PL, brak w PL podnosi KeyError (blad programisty,
  nie uzytkownika).
- Placeholdery w formacie {nazwa}; spojnosc placeholderow miedzy
  PL i EN sprawdza validate_catalog() i testy.
- Klucze: modul.<id>, akcja.<id>, ustawienia.<id>, a11y.<id>,
  naglowek.<id>.
"""

from __future__ import annotations

import re

LANGUAGES = ("pl", "en")
DEFAULT_LANGUAGE = "pl"

STRINGS: dict[str, dict[str, str]] = {
    "pl": {
        "naglowek.podtytul": (
            "Jedna aplikacja: czat lokalny, Game Builder, App Builder, "
            "foto, wideo, glos, modele i integracja 235 repozytoriow. "
            "Koszt 0 zl, offline-first."
        ),
        "modul.czat": "Czat",
        "modul.agenci": "Agenci",
        "modul.przegladarka": "Przegladarka",
        "modul.workflow": "Workflow",
        "modul.game": "Game Builder",
        "modul.app": "App Builder",
        "modul.foto": "Foto",
        "modul.wideo": "Wideo",
        "modul.glos": "Glos",
        "modul.modele": "Modele",
        "modul.integracja": "Integracja 235",
        "modul.prywatnosc": "Prywatnosc",
        "modul.ustawienia": "Ustawienia",
        "akcja.wyslij": "Wyslij",
        "akcja.dalej": "Dalej",
        "akcja.od_nowa": "Od nowa",
        "akcja.zglos": "Zglos nieodpowiednia tresc",
        "akcja.zapisano": "Zapisano ustawienia.",
        "ustawienia.tytul": "Ustawienia",
        "ustawienia.jezyk": "Jezyk interfejsu",
        "ustawienia.jezyk_pl": "Polski",
        "ustawienia.jezyk_en": "English",
        "ustawienia.rozmiar_tekstu": "Rozmiar tekstu: {procent}%",
        "ustawienia.tryb_ciemny": "Tryb ciemny",
        "ustawienia.tryb_systemowy": "Systemowy",
        "ustawienia.tryb_jasny": "Jasny",
        "ustawienia.tryb_ciemny_opcja": "Ciemny",
        "ustawienia.opis": (
            "Ustawienia dzialaja od razu i sa zapisywane lokalnie "
            "(kategoria ustawienia w eksporcie danych). Rozmiar "
            "tekstu doklada sie do ustawien systemowych Androida."
        ),
        "a11y.modul": "Modul {nazwa}",
        "a11y.modul_wybrany": "Modul {nazwa}, wybrany",
        "a11y.zmniejsz": "Zmniejsz: {nazwa}",
        "a11y.zwieksz": "Zwieksz: {nazwa}",
        "a11y.wybor": "{nazwa}: {opcja}",
        "a11y.wybor_wybrany": "{nazwa}: {opcja}, wybrana opcja",
        "a11y.wiadomosc": "Pole wiadomosci do czatu lokalnego",
        "a11y.limit_krokow": "Limit krokow",
        "a11y.retry": "Retry wezla",
        "a11y.rozmiar_tekstu": "Rozmiar tekstu",
    },
    "en": {
        "naglowek.podtytul": (
            "One app: local chat, Game Builder, App Builder, photo, "
            "video, voice, models and integration of 235 repositories. "
            "Cost 0 zl, offline-first."
        ),
        "modul.czat": "Chat",
        "modul.agenci": "Agents",
        "modul.przegladarka": "Browser",
        "modul.workflow": "Workflow",
        "modul.game": "Game Builder",
        "modul.app": "App Builder",
        "modul.foto": "Photo",
        "modul.wideo": "Video",
        "modul.glos": "Voice",
        "modul.modele": "Models",
        "modul.integracja": "Integration 235",
        "modul.prywatnosc": "Privacy",
        "modul.ustawienia": "Settings",
        "akcja.wyslij": "Send",
        "akcja.dalej": "Next",
        "akcja.od_nowa": "Restart",
        "akcja.zglos": "Report inappropriate content",
        "akcja.zapisano": "Settings saved.",
        "ustawienia.tytul": "Settings",
        "ustawienia.jezyk": "Interface language",
        "ustawienia.jezyk_pl": "Polski",
        "ustawienia.jezyk_en": "English",
        "ustawienia.rozmiar_tekstu": "Text size: {procent}%",
        "ustawienia.tryb_ciemny": "Dark mode",
        "ustawienia.tryb_systemowy": "System",
        "ustawienia.tryb_jasny": "Light",
        "ustawienia.tryb_ciemny_opcja": "Dark",
        "ustawienia.opis": (
            "Settings apply immediately and are stored locally "
            "(settings category in data export). Text size adds to "
            "the Android system font scale."
        ),
        "a11y.modul": "Module {nazwa}",
        "a11y.modul_wybrany": "Module {nazwa}, selected",
        "a11y.zmniejsz": "Decrease: {nazwa}",
        "a11y.zwieksz": "Increase: {nazwa}",
        "a11y.wybor": "{nazwa}: {opcja}",
        "a11y.wybor_wybrany": "{nazwa}: {opcja}, selected option",
        "a11y.wiadomosc": "Message field for the local chat",
        "a11y.limit_krokow": "Step limit",
        "a11y.retry": "Node retry",
        "a11y.rozmiar_tekstu": "Text size",
    },
}

_PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")


def placeholders(text: str) -> set[str]:
    return set(_PLACEHOLDER.findall(text))


def t(key: str, language: str = DEFAULT_LANGUAGE, **params: object) -> str:
    """Tekst dla klucza; fallback EN -> PL; brak w PL = KeyError."""
    if language not in LANGUAGES:
        raise ValueError(f"nieznany jezyk: {language}")
    text = STRINGS[language].get(key)
    if text is None:
        text = STRINGS[DEFAULT_LANGUAGE][key]
    return text.format(**params) if params else text


def module_keys() -> list[str]:
    return sorted(k for k in STRINGS[DEFAULT_LANGUAGE]
                  if k.startswith("modul."))


def validate_catalog() -> list[str]:
    """Lista problemow katalogu; pusta = katalog spojny."""
    problems: list[str] = []
    pl_keys = set(STRINGS[DEFAULT_LANGUAGE])
    for language in LANGUAGES:
        keys = set(STRINGS[language])
        for key in sorted(pl_keys - keys):
            problems.append(f"{language}: brak klucza {key}")
        for key in sorted(keys - pl_keys):
            problems.append(f"{language}: nadmiarowy klucz {key}")
        for key, text in sorted(STRINGS[language].items()):
            if not text.strip():
                problems.append(f"{language}: pusty tekst {key}")
            if key in pl_keys and placeholders(text) != placeholders(
                    STRINGS[DEFAULT_LANGUAGE][key]):
                problems.append(
                    f"{language}: placeholdery {key} niezgodne z PL")
    return problems
