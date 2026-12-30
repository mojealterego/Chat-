# browser-use — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu, nie rozpakowywano paczki do uruchomienia. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `browser-use-main.zip` |
| SHA-256 | `0b3037f25a2880c87f590f0705c5931d7d84505c9c91dcb65f122689a5593476` |
| Rozmiar ZIP | 1 329 775 B (1,27 MiB) |
| Wpisy ZIP | 175 (144 pliki, 31 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 2 958 992 B (2,82 MiB) |
| Współczynnik kompresji | 2,28 |
| Korzeń w ZIP | `browser-use-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip); brak symlinków i oznak bomby ZIP |
| Pliki wykonywalne / skrypty | Brak binariów; 73 × `.py`, 3 × `.sh` w `bin/` |
| Sekrety (tylko nazwy) | Tylko `.env.example` (szablon, treści nie pobierano) |

## Co to jest

browser-use w wersji deklarowanej w `pyproject.toml` jako **1.0.6** (Python ≥ 3.11) — agent przeglądarkowy: „Browser agent on Pydantic AI: one persistent Python REPL on raw CDP, cloud or local Chrome”. Steruje Chrome przez Chrome DevTools Protocol, ma warstwę MCP (`mcp==2.3.0`), obsługę modeli OpenAI/Anthropic/Google przez pydantic-ai oraz liczenie kosztu przebiegu.

## Licencja (zweryfikowana w pliku)

`LICENSE` — **MIT License**, Copyright (c) 2024 Gregor Zunic; `pyproject.toml`: `license = "MIT"`. Włączenie kodu prawnie możliwe przy zachowaniu atrybucji, ale patrz decyzja niżej.

## Główne katalogi

- `browser_use/` — 51 plików, 739 010 B (kod agenta)
- `tests/` — 24 pliki, 846 679 B
- `static/` — 11 plików, 672 627 B (zasoby graficzne)
- `skills/` — 19 plików, 143 324 B
- korzeń — 17 plików, 493 890 B; `.github/`, `bin/`, `scripts/`

Rozszerzenia: `.py` ×73, `.md` ×30, `.yml` ×11, `.png` ×5, `.svg` ×4.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Kod Pythona i desktopowe Chrome/CDP nie wejdą do APK, ale to cenny wzorzec narzędzia „przeglądarka” dla agenta Chat+: pętla obserwacja → akcja, trwała sesja, zatwierdzanie działań przez użytkownika, limit kosztu/kroków, interfejs MCP. Własna implementacja w Kotlinie może sterować WebView/Custom Tabs w granicach zgód użytkownika albo łączyć się przez MCP z zewnętrznym sidecarem browser-use na komputerze/serwerze (wtedy jako zależność MIT poza APK).

## Decyzja i priorytet

- **Decyzja: własny zamiennik** (wzorzec narzędzia przeglądarki i MCP reimplementowany w Kotlinie; opcjonalnie sidecar poza APK)
- **Priorytet: 4/5**
