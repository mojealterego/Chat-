# dify — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `dify-main.zip` |
| SHA-256 | `eefeba6b8e30a6992a9c95122e06832a1768f903b9e38e246c3200cb8f650b4c` |
| Rozmiar ZIP | 44 540 669 B (42,48 MiB) |
| Wpisy ZIP | 20 052 (16 329 plików, 3 723 katalogi) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 151 773 979 B (144,74 MiB) |
| Korzeń w ZIP | `dify-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip); brak oznak bomby ZIP. 6 symlinków (m.in. `.claude/skills/*`, przykłady OpenAPI) — nie podążać za symlinkami |
| Pliki wykonywalne / wagi | Brak binariów i wag; 5 110 × `.py`, 4 655 × `.tsx`, 2 912 × `.ts`, 74 × `.go` |
| Sekrety (tylko nazwy) | Szablony `.env.example` (api, docker, e2e, cli) oraz pliki kodu o nazwach `*credentials*`/`secret_key.py`; testowe `cli/test/fixtures/tls/cert.pem` i `key.pem`. Treści sekretów nie pobierano |

## Co to jest

Dify — platforma do budowy aplikacji LLM: wizualny builder workflow i agentów, RAG/bazy wiedzy, zarządzanie promptami i modelami, API, konsola webowa (Next.js) i backend Python, wdrożenie Docker. Jedna z największych paczek w intake — pełny produkt serwerowy, nie biblioteka mobilna.

## Licencja (zweryfikowana w pliku)

`LICENSE` — **zmodyfikowana Apache License 2.0 z dodatkowymi warunkami**:

1. Użycie komercyjne dozwolone, **ale** uruchomienie usługi multi-tenant (wiele workspace'ów) na kodzie Dify wymaga osobnej licencji komercyjnej producenta.
2. We frontendzie nie wolno usuwać ani modyfikować logo i informacji o prawach autorskich Dify (ograniczenie nie dotyczy użycia bez frontendu).

To nie jest czysta Apache-2.0 — kodu, a zwłaszcza frontendu z logo, nie kopiować do Chat+.

## Główne katalogi

- `web/` — 8 759 plików, 72 808 173 B (konsola Next.js)
- `api/` — 5 110 plików, 59 314 218 B (backend Python)
- `packages/` — 1 325 plików, 11 110 721 B; `dify-agent/` — 256 plików; `docker/` — 91 plików

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Wzorce produktowe warte własnej implementacji: model workflow/agentów (węzły, zmienne, narzędzia), pipeline RAG (chunking, indeks, cytowanie źródeł), rejestr dostawców modeli i narzędzi MCP, wersjonowanie promptów. Cała platforma jest za ciężka i licencyjnie ograniczona (multi-tenant, logo), więc do Chat+ trafia własny, lekki odpowiednik tych mechanik w Kotlinie; ewentualny backend Dify mógłby działać tylko jako osobny, jednopodmiotowy serwer poza APK.

## Decyzja i priorytet

- **Decyzja: własny zamiennik** (mechaniki workflow/RAG/agentów reimplementowane w Kotlinie; kodu i frontendu Dify nie kopiować; usługa multi-tenant wymagałaby licencji komercyjnej)
- **Priorytet: 4/5**
