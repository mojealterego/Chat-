# ag2 — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu, nie rozpakowywano paczki. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `ag2-main.zip` |
| SHA-256 | `e857cdb4fc73f6847dc54a6ea1d99ce312c9fb948435b1229dccfe6786e265de` |
| Rozmiar ZIP | 4 380 653 B (4,18 MiB) |
| Wpisy ZIP | 1 958 (1 697 plików, 261 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 13 376 417 B (12,76 MiB) |
| Współczynnik kompresji | 3,32 |
| Korzeń w ZIP | `ag2-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip); brak oznak bomby ZIP. **2 symlinki**: `test/CLAUDE.md`, `website/CLAUDE.md` — przy ewentualnym rozpakowaniu nie podążać za symlinkami |
| Pliki wykonywalne / skrypty | Brak binariów; 6 × `.sh` w `scripts/` (lint/dokumentacja), 1 266 × `.py` |
| Sekrety (tylko nazwy) | Brak plików `.env`/kluczy. Nazwy z „token/credentials" dotyczą liczenia tokenów i testów konfiguracji, np. `ag2/policies/token_budget.py`, `test/live/test_openai_credentials.py` |

## Co to jest

AG2 (następca AutoGen) w wersji deklarowanej w `pyproject.toml` jako **1.3.2**, Python ≥ 3.11 — framework do budowy agentów AI i współpracy wielu agentów: orkiestracja rozmów, narzędzia (tool use), human-in-the-loop, middleware, polityki budżetów tokenów, kompaktowanie historii, sieć agentów (hub + kanały), integracje MCP/A2A/AG-UI. README zaznacza, że klasyczny namespace `autogen` (`ConversableAgent`, `GroupChat`) przeniesiono do osobnego repozytorium AG2 Classic; ta paczka to nowy protokół `import ag2`.

## Licencja (zweryfikowana w pliku)

`LICENSE` (11 384 B) — **Apache License 2.0**; `pyproject.toml`: `license = "Apache-2.0"`. Katalog `license_original/` zachowuje oryginalne licencje poprzednika: `LICENSE_original_MIT` (MIT, Microsoft Corporation) i `LICENSE-CC` (CC BY 4.0 — dokumentacja). Włączenie kodu byłoby prawnie możliwe przy zachowaniu atrybucji, ale patrz decyzja niżej.

## Główne katalogi

- `ag2/` — 543 pliki, 4 000 931 B (kod frameworka: m.in. `a2a/`, `a2ui/`, `acp/`, `ag_ui/`, `config/`, `eval/`, `extensions/`, `history/`, `hitl/`, `knowledge/`, `live/`, `mcp/`, `middleware/`, `network/`, `policies/`, `tools/`)
- `test/` — 705 plików, 5 387 266 B
- `website/` — 275 plików, 2 213 124 B (dokumentacja)
- `examples/` — 57 plików, 90 135 B
- `docs/` — 46 plików, 197 181 B
- `.github/` — 44 pliki, 95 716 B
- `scripts/` — 7 plików; `license_original/` — 2 pliki
- Korzeń (18 plików, 1 363 121 B, w tym `uv.lock` 1 255 575 B): `README.md`, `pyproject.toml`, `LICENSE`, `NOTICE.md` i in.

Rozszerzenia: `.py` ×1 266, `.mdx` ×163, `.md` ×91, `.json` ×34, pozostałe drobne.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Kod Pythona nie wejdzie do aplikacji Android (brak sensownego runtime'u, rozmiar, zależność od zewnętrznych API modeli), ale to **najcenniejsza paczka z tej piątki jako wzorzec architektoniczny** do samodzielnej reimplementacji w Kotlinie wokół lokalnego silnika GGUF:

- model agenta: pętla rozmowy, wywołania narzędzi, human-in-the-loop (zatwierdzanie akcji w UI czatu),
- middleware i polityki: limit/budżet tokenów, obserwator zużycia — kluczowe przy ograniczonym kontekście GGUF,
- kompaktowanie/podsumowywanie historii rozmowy,
- orkiestracja wielu „person"/agentów lokalnych (odpowiednik group chat) bez chmury,
- warstwa konfiguracji dostawców modeli — mapowalna na wybór lokalnego modelu GGUF / opcjonalnego API,
- ewentualnie protokoły MCP/A2A, gdyby Chat+ miał łączyć się z zewnętrznymi narzędziami/agentami.

Alternatywa: gdyby Chat+ miał opcjonalny backend serwerowy, AG2 mógłby działać tam jako zależność (Apache-2.0) — to decyzja odrębna od klienta Android.

## Decyzja i priorytet

- **Decyzja: własny zamiennik** (reimplementacja wzorców w Kotlinie; kodu Pythona nie włączać do APK)
- **Priorytet: 4/5**
