#!/usr/bin/env python3
"""Kreator Aplikacji: archetyp + styl -> JSON IR App Buildera (0 zl,
placeholder-first). Kazdy wygenerowany projekt przechodzi validator.py.

Archetypy: lista-detail, formularz, dashboard, czat, sklep, galeria-foto.
Uzycie: python3 wizard.py <archetyp> [tytul] > aplikacja.json
"""
import json
import re
import sys

ARCHETYPES = ("lista-detail", "formularz", "dashboard", "czat", "sklep",
              "galeria-foto")


def _slug(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s or "aplikacja"


def _base(archetype, title, style):
    return {
        "ir_version": "1.0",
        "app": {"id": _slug(title), "title": title, "archetype": archetype,
                "style": style, "package": f"pl.mojealterego.{_slug(title).replace('-', '')}"},
        "start_screen": "start",
        "screens": [], "data_models": [], "permissions": [],
        "assets": [], "provenance": {"ai_assets": []},
    }


def _model(mid, fields):
    return {"id": mid, "fields": [{"id": f, "type": t} for f, t in fields]}


def generate(archetype, title="Moja aplikacja", style="prestige"):
    if archetype not in ARCHETYPES:
        raise ValueError(f"nieznany archetyp {archetype!r}; dostepne: {ARCHETYPES}")
    doc = _base(archetype, title, style)

    if archetype == "lista-detail":
        doc["data_models"] = [_model("pozycja", [("nazwa", "string"),
                                                 ("opis", "string"),
                                                 ("data", "date")])]
        doc["screens"] = [
            {"id": "start", "kind": "list", "title": title,
             "components": [{"id": "lista", "kind": "list", "model": "pozycja",
                             "fields": ["nazwa", "data"]}],
             "actions": [{"id": "otworz", "kind": "navigate", "label": "Otworz",
                          "target": "szczegoly"},
                         {"id": "dodaj", "kind": "navigate", "label": "Dodaj",
                          "target": "edycja"}]},
            {"id": "szczegoly", "kind": "detail", "title": "Szczegoly",
             "components": [{"id": "detal", "kind": "detail", "model": "pozycja",
                             "fields": ["nazwa", "opis", "data"]}],
             "actions": [{"id": "usun", "kind": "delete", "label": "Usun",
                          "model": "pozycja", "target": "start"}]},
            {"id": "edycja", "kind": "form", "title": "Nowa pozycja",
             "components": [{"id": "formularz", "kind": "form", "model": "pozycja",
                             "fields": ["nazwa", "opis"],
                             "form_fields": [
                                 {"id": "nazwa", "required": True,
                                  "validation": "niepuste"},
                                 {"id": "opis", "required": False}]}],
             "actions": [{"id": "zapisz", "kind": "submit", "label": "Zapisz",
                          "model": "pozycja", "target": "start"}]},
        ]

    elif archetype == "formularz":
        doc["data_models"] = [_model("zgloszenie", [("imie", "string"),
                                                    ("email", "string"),
                                                    ("tresc", "string")])]
        doc["screens"] = [
            {"id": "start", "kind": "form", "title": title,
             "components": [{"id": "formularz", "kind": "form", "model": "zgloszenie",
                             "fields": ["imie", "email", "tresc"],
                             "form_fields": [
                                 {"id": "imie", "required": True,
                                  "validation": "niepuste"},
                                 {"id": "email", "required": True,
                                  "validation": "email"},
                                 {"id": "tresc", "required": True,
                                  "validation": "min:10"}]}],
             "actions": [{"id": "wyslij", "kind": "submit", "label": "Wyslij",
                          "model": "zgloszenie", "target": "dziekujemy"}]},
            {"id": "dziekujemy", "kind": "custom", "title": "Dziekujemy",
             "components": [{"id": "tekst", "kind": "text"}],
             "actions": [{"id": "wroc", "kind": "navigate", "label": "Wroc",
                          "target": "start"}]},
        ]

    elif archetype == "dashboard":
        doc["data_models"] = [_model("pomiar", [("nazwa", "string"),
                                                ("wartosc", "float"),
                                                ("data", "date")])]
        doc["tabs"] = ["start", "lista"]
        doc["screens"] = [
            {"id": "start", "kind": "dashboard", "title": title,
             "components": [{"id": "wykres", "kind": "chart", "model": "pomiar",
                             "fields": ["nazwa", "wartosc"]}],
             "actions": [{"id": "do-listy", "kind": "navigate", "label": "Dane",
                          "target": "lista"}]},
            {"id": "lista", "kind": "list", "title": "Pomiary",
             "components": [{"id": "lista", "kind": "list", "model": "pomiar",
                             "fields": ["nazwa", "wartosc", "data"]}],
             "actions": [{"id": "dodaj", "kind": "navigate", "label": "Dodaj",
                          "target": "edycja"}]},
            {"id": "edycja", "kind": "form", "title": "Nowy pomiar",
             "components": [{"id": "formularz", "kind": "form", "model": "pomiar",
                             "fields": ["nazwa", "wartosc"],
                             "form_fields": [
                                 {"id": "nazwa", "required": True,
                                  "validation": "niepuste"},
                                 {"id": "wartosc", "required": True,
                                  "validation": "liczba"}]}],
             "actions": [{"id": "zapisz", "kind": "submit", "label": "Zapisz",
                          "model": "pomiar", "target": "lista"}]},
        ]

    elif archetype == "czat":
        doc["data_models"] = [_model("wiadomosc", [("tresc", "string"),
                                                   ("autor", "string"),
                                                   ("data", "date")])]
        doc["permissions"] = [{"name": "internet"}]
        doc["ai_policy"] = {
            "disclosure": "Tresc wygenerowana lub wspierana przez AI",
            "report_action": True}
        doc["screens"] = [
            {"id": "start", "kind": "chat", "title": title,
             "components": [{"id": "rozmowa", "kind": "chat", "model": "wiadomosc",
                             "fields": ["tresc", "autor"], "generated_ai": True}],
             "actions": [
                 {"id": "generuj", "kind": "ai_generate", "label": "Odpowiedz AI"},
                 {"id": "zglos", "kind": "report", "label": "Zglos tresc"},
                 {"id": "ustawienia", "kind": "navigate", "label": "Ustawienia",
                  "target": "ustawienia"}]},
            {"id": "ustawienia", "kind": "settings", "title": "Ustawienia",
             "components": [{"id": "tekst", "kind": "text"}],
             "actions": [{"id": "wroc", "kind": "navigate", "label": "Wroc",
                          "target": "start"}]},
        ]

    elif archetype == "sklep":
        doc["data_models"] = [
            _model("produkt", [("nazwa", "string"), ("cena", "money"),
                               ("opis", "string"), ("zdjecie", "image")]),
            _model("zamowienie", [("produkt", "string"), ("ilosc", "int"),
                                  ("email", "string")])]
        doc["tabs"] = ["start", "koszyk"]
        doc["screens"] = [
            {"id": "start", "kind": "list", "title": title,
             "components": [{"id": "katalog", "kind": "list", "model": "produkt",
                             "fields": ["nazwa", "cena", "zdjecie"]},
                            {"id": "szukaj", "kind": "search"}],
             "actions": [{"id": "otworz", "kind": "navigate", "label": "Produkt",
                          "target": "produkt"}]},
            {"id": "produkt", "kind": "detail", "title": "Produkt",
             "components": [{"id": "detal", "kind": "detail", "model": "produkt",
                             "fields": ["nazwa", "cena", "opis", "zdjecie"]}],
             "actions": [{"id": "do-koszyka", "kind": "save",
                          "label": "Do koszyka", "model": "zamowienie",
                          "target": "koszyk"}]},
            {"id": "koszyk", "kind": "form", "title": "Koszyk",
             "components": [{"id": "formularz", "kind": "form",
                             "model": "zamowienie", "fields": ["ilosc", "email"],
                             "form_fields": [
                                 {"id": "ilosc", "required": True,
                                  "validation": "liczba>0"},
                                 {"id": "email", "required": True,
                                  "validation": "email"}]}],
             "actions": [{"id": "zamow", "kind": "submit", "label": "Zamow",
                          "model": "zamowienie", "target": "start"}]},
        ]

    elif archetype == "galeria-foto":
        doc["data_models"] = [_model("zdjecie", [("tytul", "string"),
                                                 ("plik", "image"),
                                                 ("data", "date")])]
        doc["permissions"] = [
            {"name": "camera", "rationale": "robienie zdjec do galerii"},
            {"name": "storage"}]
        doc["screens"] = [
            {"id": "start", "kind": "gallery", "title": title,
             "components": [{"id": "galeria", "kind": "gallery", "model": "zdjecie",
                             "fields": ["tytul", "plik"]}],
             "actions": [{"id": "otworz", "kind": "navigate", "label": "Zdjecie",
                          "target": "podglad"}]},
            {"id": "podglad", "kind": "detail", "title": "Podglad",
             "components": [{"id": "obraz", "kind": "image", "model": "zdjecie",
                             "fields": ["plik", "tytul", "data"]}],
             "actions": [{"id": "udostepnij", "kind": "share",
                          "label": "Udostepnij"},
                         {"id": "usun", "kind": "delete", "label": "Usun",
                          "model": "zdjecie", "target": "start"}]},
        ]

    return doc


def main(argv):
    if len(argv) < 2 or argv[1] not in ARCHETYPES:
        print(f"Uzycie: wizard.py <{'|'.join(ARCHETYPES)}> [tytul]")
        return 2
    title = argv[2] if len(argv) > 2 else "Moja aplikacja"
    print(json.dumps(generate(argv[1], title), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
