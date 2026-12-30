# Komponenty Chat+

Każdy włączony komponent żyje w `components/<nazwa>/` i ma plik
`PROVENANCE.md` (źródło: repo i HEAD, licencja, co skopiowano, co
zastąpiono własną wersją i dlaczego, testy).

Rejestr wszystkich 18 repozytoriów, decyzje licencyjne i kolejność
włączania: `docs/COMPONENTS.md`.

Zasady:
- Oryginalne repozytoria źródłowe zostają bez zmian — tylko odczyt
  i kopiowanie do Chat-.
- Komponent niezgodny licencyjnie nie jest kopiowany; zastępuje go
  własna implementacja zgodna z projektem.
- Żadnych sekretów, wag modeli ani plików `.env` w komponentach.
- Zapisy punkt po punkcie od razu na `main`, weryfikowane odczytem HEAD.
