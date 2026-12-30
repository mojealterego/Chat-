# Blood (blood-dev) — inwentaryzacja paczki do Chat+

Data inwentaryzacji: 2026-12-30. Metoda: tylko odczyt listy ZIP oraz tekstów
README/licencji/manifestów (w sandboxie `/opt/hatch/bin/run-sandboxed`).
Nic nie rozpakowano i nie wykonano żadnego kodu z paczki.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `blood-dev.zip` |
| SHA-256 | `83368f32b0c6a18d3df07efd83cd68070b3a898d33f6a23cf35936bb816658f8` |
| Rozmiar ZIP | 61 817 269 B (58,95 MiB) |
| Wpisy w ZIP | 8 953 (8 099 plików, 854 katalogi) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 255 159 915 B (243,34 MiB), współczynnik ≈ 4,13 |
| Katalog główny w paczce | `blood-dev/` |
| Bezpieczeństwo ZIP | brak ścieżek bezwzględnych/`..`/backslash (zip-slip), brak symlinków, brak wpisów szyfrowanych, brak oznak bomby ZIP |
| Licencja | **MIT** (Copyright (c) 2026 Anomaly) — zweryfikowana z pliku `LICENSE` |
| Decyzja dla Chat+ | **własny zamiennik** (nie włączać paczki) |
| Priorytet | **2/5** (5 = najwyższy) |

## Co to jest

Blood — nowy, ogólnego przeznaczenia język programowania (kompilacja do kodu
natywnego i WebAssembly), wraz z kompilatorem, biblioteką standardową
i dużym zestawem pakietów, wszystko napisane głównie w samym Blood
(6 849 plików `.blood`, ok. 238 MB). README wprost ostrzega: wczesna
pre-alpha, brak kompatybilności wstecznej przed 1.0, checker własności ma
znane luki. Platformy docelowe to głównie macOS/Linux/Windows; w pakietach
jest m.in. `ui` (natywne UI, także host Android), `mcp` (klient/serwer MCP),
`grammar` (ograniczanie wyjścia modelu gramatyką JSON Schema/regex/EBNF)
oraz `gguf` (oznaczony „early”: nagłówki, metadane i tabele tensorów GGUF —
bez inferencji).

## Spis treści paczki (główne elementy)

- `pkg/` — 2 952 pliki (m.in. `pkg/ui/` 444, `pkg/bsqlite/` 294,
  `pkg/http/` 216, `pkg/image/` 131, `pkg/audio/` 115, `pkg/mcp/` 79).
- `compiler/` — 2 452 pliki; `tools/` — 733 (w tym `tools/binsec/scripts/`
  492 skrypty testowe); `std/` — 686; `apps/` — 676; `site/` — 201;
  `bench/` — 173; `docs/` — 58; `.github/` — 47; `examples/` — 36;
  `editors/` — 34 (TextMate, tree-sitter).
- Pliki w korzeniu: `README.md` (+ wersje zh/zht), `LICENSE`,
  `THIRD-PARTY-NOTICES.md`, `UNICODE-LICENSE.txt`, `AGENTS.md`, `CLAUDE.md`,
  `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `package.blood`, `workspace.blood`.
- Rozszerzenia: `.blood` 6 849, `.ini` 492, `.md` 283, `.c` 70, `.sh` 58,
  `.h` 54, `.woff2` 29.
- Największy plik: `bench/bvr/fixtures/zstd_frame.bin` (1,2 MB, fixture
  testowy). Brak wag modeli i brak plików `.gguf`.

## Licencje i zależności (zweryfikowane z paczki)

- Kod: MIT (`LICENSE`; ten sam tekst w `editors/textmate/LICENSE`,
  manifesty edytorów deklarują MIT).
- `THIRD-PARTY-NOTICES.md` wymienia komponenty pochodne, m.in. Unicode
  License V3 (dane znakowe), Apache-2.0 (notcurses, Project Wycheproof),
  BSD (Zstandard), MIT (libdeflate, Ghostty, musl) i FDLIBM — przy
  kopiowaniu fragmentów trzeba przenieść odpowiednie noty.

## Sekrety i treści NSFW

- Pliki sekretopodobne (tylko nazwy): brak `.env`, `.pem`, `.key`,
  credentials. 23 pliki `.ini` w `tools/binsec/scripts/` mają „secret”
  w nazwie (skrypty testów kryptograficznych, np. nazwy typu
  `*_keyed_secret_msg.ini`, `tls_derive_secret_*.ini`) — to nazwy testów,
  treści nie czytano. Ponadto skrypty CI `.github/release/cloudflare-token.sh`
  i `.github/release/with-secrets.sh` (nazwy wskazują na obsługę sekretów
  w release; treści nie czytano). Pozostałe trafienia „token/secret” to
  zwykły kod (parser, tokeny UI, `std/crypto/secret.blood`).
- Treści NSFW: nie stwierdzono.

## Wkład do Chat+

Bezpośredni wkład niski: to pre-alpha język i ekosystem desktopowy, nie
komponent Android/GGUF; włączenie oznaczałoby zależność od niedojrzałego
toolchainu i 243 MB źródeł. Wartościowe jako inspiracja do własnych
implementacji w Kotlinie: inspekcja metadanych GGUF przed załadowaniem
modelu (pakiet `gguf`), ograniczanie wyjścia modelu gramatyką (`grammar`),
integracja MCP (`pkg/mcp`) oraz podejście do testów własnościowych.

## Decyzja

**Własny zamiennik, priorytet 2/5.** Nie włączać paczki do Chat+; ewentualnie
odtworzyć wybrane pomysły (metadane GGUF, gramatyki wyjścia, MCP) we własnym
kodzie. Licencja MIT nie jest przeszkodą, przeszkodą jest dojrzałość
(pre-alpha) i brak dopasowania do Androida.
