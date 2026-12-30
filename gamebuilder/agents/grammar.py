"""Ograniczenia wyjscia modelu: tylko poprawny JSON IR.

Dwie warstwy:
1. JSON_IR_GRAMMAR — gramatyka GBNF dla llama.cpp (--grammar-file),
   ograniczajaca dekodowanie do skladni JSON (obiekt na najwyzszym
   poziomie). Semantyke (graf, provenance) egzekwuje walidator.
2. extract_json_ir — twarda ekstrakcja po stronie hosta: odrzuca
   wszystko, co nie jest jednym obiektem JSON (dopuszcza jedno
   ogrodzenie ```json, bo male modele czesto je dokladaja mimo
   instrukcji; tekst poza JSON = blad i petla prosi o poprawke).
"""
import json

JSON_IR_GRAMMAR = r'''
root   ::= "{" ws (pair ("," ws pair)*)? "}" ws
pair   ::= string ws ":" ws value
value  ::= object | array | string | number | "true" | "false" | "null"
object ::= "{" ws (pair ("," ws pair)*)? "}" ws
array  ::= "[" ws (value ("," ws value)*)? "]" ws
string ::= "\"" ([^"\\] | "\\" (["\\/bfnrt] | "u" [0-9a-fA-F] [0-9a-fA-F] [0-9a-fA-F] [0-9a-fA-F]))* "\"" ws
number ::= "-"? ("0" | [1-9] [0-9]*) ("." [0-9]+)? ([eE] [-+]? [0-9]+)? ws
ws     ::= [ \t\n]*
'''.strip() + "\n"

OUTPUT_RULES_PL = (
    "Zasady wyjscia: zwroc wylacznie jeden dokument JSON IR v1.0. "
    "Zadnego tekstu przed/po, zadnych komentarzy. Jesli dostajesz "
    "bledy walidatora, popraw dokument i zwroc calosc od nowa."
)


class OutputError(ValueError):
    """Wyjscie modelu nie jest jednym dokumentem JSON IR."""


def extract_json_ir(text):
    if not isinstance(text, str) or not text.strip():
        raise OutputError("puste wyjscie modelu")
    body = text.strip()
    if body.startswith("```"):
        lines = body.splitlines()
        if len(lines) < 3 or not lines[-1].strip().startswith("```"):
            raise OutputError("niedomkniete ogrodzenie markdown")
        body = "\n".join(lines[1:-1]).strip()
    try:
        doc = json.loads(body)
    except json.JSONDecodeError as exc:
        raise OutputError(f"wyjscie nie jest poprawnym JSON: {exc}") from exc
    if not isinstance(doc, dict):
        raise OutputError("JSON IR musi byc obiektem, nie lista/wartoscia")
    return doc
