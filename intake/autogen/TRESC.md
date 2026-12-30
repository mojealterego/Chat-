# autogen — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu, nie rozpakowywano paczki. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `autogen-main.zip` |
| SHA-256 | `562eb2ba3aaf0569b7e4f5ea30808b31e2214f7c60d8a041d411a275e001a628` |
| Rozmiar ZIP | 24 015 193 B (22,90 MiB) |
| Wpisy ZIP | 2 320 (1 837 plików, 483 katalogi) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 48 346 533 B (46,11 MiB) |
| Współczynnik kompresji | 2,06 |
| Korzeń w ZIP | `autogen-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych, `..` (zip-slip) i symlinków; brak oznak bomby ZIP |
| Pliki wykonywalne / skrypty | Brak binariów; skrypty `.sh` ×6, `.ps1` ×2; `.py` ×546, `.cs` ×497 |
| Sekrety (tylko nazwy) | `python/packages/autogen-studio/frontend/.env.default` (plik przykładowy — wartości nie odczytywano); pozostałe trafienia „token" to nazwy modułów liczenia tokenów/anulowania |

## Co to jest

Microsoft AutoGen — framework aplikacji wieloagentowych w dwóch implementacjach: Python (`autogen-core`, `autogen-agentchat`, `autogen-ext`, AutoGen Studio z frontendem) i .NET. **README w paczce wprost informuje, że projekt jest zarchiwizowany i nieutrzymywany** (brak poprawek bezpieczeństwa; następca: Microsoft Agent Framework). Największy plik to przykładowy PDF 31 534 925 B w `dotnet/samples/dev-team/seed-memory/`.

## Licencja (zweryfikowana w pliku)

- `LICENSE` (18 650 B) — **CC BY 4.0** (dokumentacja/materiały)
- `LICENSE-CODE` (1 141 B) — **MIT**, Copyright Microsoft Corporation (kod; kopie także w poszczególnych pakietach Pythona)

Prawnie włączenie kodu byłoby możliwe (MIT, z atrybucją), ale status archiwalny i duplikacja z AG2 przemawiają przeciw.

## Główne katalogi

- `python/` — 1 023 pliki, 12 933 743 B, w tym `packages/autogen-ext` (238), `packages/autogen-studio` (228), `packages/autogen-core` (100), `packages/autogen-agentchat` (68), `packages/agbench` (56), dokumentacja i przykłady
- `dotnet/` — 752 pliki, 35 189 555 B (głównie przykłady; sam `samples/dev-team` to 31 624 008 B przez PDF)
- `docs/` — 22 pliki; `.github/` — 18 plików; `protos/` — 2 pliki; `.devcontainer/`, `.azure/` — drobne
- Korzeń (13 plików, 72 677 B): `README.md`, `LICENSE`, `LICENSE-CODE`, `SECURITY.md` i in.

Rozszerzenia: `.py` ×546, `.cs` ×497, `.md` ×162, `.tsx` ×96, `.ipynb` ×49, `.json` ×42, pozostałe drobne.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Bezpośredni: żaden (Python/.NET, projekt zarchiwizowany, projektowany pod API chmurowe). Jako materiał porównawczy wzorców do własnej reimplementacji: zespoły agentów i warunki terminacji rozmowy, kontekst modelu ograniczony budżetem tokenów, strumieniowanie zdarzeń do UI, koncepcja AutoGen Studio (wizualna konfiguracja agentów — inspiracja dla ekranu ustawień person w Chat+). W praktyce te same potrzeby lepiej pokrywa nowszy AG2 z tej samej piątki paczek; AutoGen warto trzymać wyłącznie jako referencję historyczną, nie jako zależność.

## Decyzja i priorytet

- **Decyzja: własny zamiennik** (tylko wzorce; nie włączać zarchiwizowanego kodu, pierwszeństwo ma AG2)
- **Priorytet: 2/5**
