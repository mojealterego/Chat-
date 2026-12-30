# Game Builder — moduł Chat+

Punkt 1 planu MVP z `docs/GAME-BUILDER-SCALENIE.md`: fundament.
Koszt 0 zł, bez kont i zakupów. Kod własny, napisany od zera;
żaden cudzy kod nie jest kopiowany bez zweryfikowanej licencji
(patrz `INTAKE-LICENCJE.md`), komponenty GPL tylko za zaporą IPC/MCP.

## Co tu jest

- `schema/json-ir.schema.json` — wersjonowany schemat **JSON IR**
  (wspólny format projektu: edytor no-code, agenci LLM i walidatory
  edytują JSON IR, eksporter tłumaczy go na sceny Godota).
- `validator.py` — walidator JSON IR, czysty Python stdlib, bez
  zależności: walidacja podstawowa struktury, unikalność id,
  istnienie odwołań, audyt grafu narracyjnego (osiągalność scen
  i zakończeń, ślepe uliczki, cykle), provenance assetów.
- `examples/mala-gra-2d.json` — przykładowy projekt: mała gra 2D
  z grafem wyboru i dwoma zakończeniami.
- `tests/test_validator.py` — testy walidatora (unittest).
- `INTAKE-LICENCJE.md` — status punktu 1 planu (intake licencji):
  co zweryfikowane, co czeka i dlaczego nic nie kopiujemy na ślepo.

## Uruchomienie

```bash
python3 gamebuilder/validator.py gamebuilder/examples/mala-gra-2d.json
python3 -m unittest discover -s gamebuilder/tests -v
```

Kod wyjścia walidatora: 0 = projekt poprawny (ostrzeżenia dopuszczalne),
1 = błędy blokujące, 2 = nie da się wczytać pliku.

## Zasady formatu JSON IR v1

- `ir_version` — wersja formatu (`"1.0"`); zmiany łamiące podnoszą
  wersję główną, eksporter odrzuca nieznaną wersję główną.
- Projekt ma sceny (`scenes`), węzły logiki (`logic_nodes`),
  assety (`assets`) i `provenance` (pochodzenie treści, w tym AI).
- Scena ma `kind` (`menu`, `level`, `dialogue`, `cutscene`,
  `ending`), opcjonalne `choices` (wybory prowadzące do scen)
  i `next` (przejście liniowe). Scena `ending` kończy rozgrywkę.
- Każdy asset ma `origin` (`placeholder`, `own`, `generated_ai`,
  `licensed`) i `license`; asset `generated_ai` wymaga wpisu
  w `provenance.ai_assets` (bramka wydania, AI Asset Ledger).
- Placeholder-first: gra ma być grywalna na placeholderach przy
  koszcie 0 zł, zanim ktokolwiek zatwierdzi płatną generację
  (`confirmOverUsd`).

## Następny punkt

Punkt 2 planu: szkielet aplikacji Android (moduły zawężone do MVP,
wersje rozstrzygnięte czystym buildem, CI 16 KB od startu) — po
domknięciu intake licencji z punktu 1 w zakresie komponentów,
które faktycznie wejdą do buildu.
