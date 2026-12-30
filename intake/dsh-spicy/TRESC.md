# DSH-Spicy — inwentaryzacja paczki do Chat+

Data inwentaryzacji: 2026-12-30. Metoda: tylko odczyt listy ZIP oraz tekstów
README/licencji/manifestów (w sandboxie `/opt/hatch/bin/run-sandboxed`).
Nic nie rozpakowano i nie wykonano żadnego kodu z paczki. Materiały
instruktażowe zawarte w paczce potraktowano wyłącznie jako dane do
inwentaryzacji.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `DSH-Spicy-main.zip` |
| SHA-256 | `d799b41908014a916b4670055c8b420e8a75e93080fda2c475812f5a1d2bd6f9` |
| Rozmiar ZIP | 2 899 125 B (2,76 MiB) |
| Wpisy w ZIP | 223 (191 plików, 32 katalogi) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 4 065 890 B (3,88 MiB), współczynnik ≈ 1,40 |
| Katalog główny w paczce | `DSH-Spicy-main/` |
| Bezpieczeństwo ZIP | brak ścieżek bezwzględnych/`..`/backslash (zip-slip), brak symlinków, brak wpisów szyfrowanych, brak oznak bomby ZIP |
| Licencja | **Apache-2.0** (kod) — zweryfikowana z pliku `LICENSE` i `package.json`; komponenty i media na osobnych licencjach (niżej) |
| Decyzja dla Chat+ | **odrzucić** |
| Priorytet | **1/5** (5 = najwyższy) |

## Co to jest

Wtyczka `dsh-qwen-studio` (wersja 3.1.3 z `package.json`) do środowiska
desktopowego DeepSeek Harness (DSH), służąca generowaniu obrazów i wideo
na własnym lub zdalnym GPU: obraz (Qwen Image, backendy MLX/MFLUX na Apple
Silicon albo ComfyUI na NVIDIA) oraz wideo/film (MiniMax H3, ComfyUI),
z kolejką zadań, galerią, presetami i przepływem wieloetapowym. Stos:
TypeScript/TSX (klient i host wtyczki) + Python (backend, pipeline filmu);
wymaga Node 22.19+/24+ i Pythona 3.12. **W paczce nie ma wag modeli** —
README podaje, że podstawowy zestaw dwóch modeli to ok. 57 GB wag pobieranych
osobno, a ich licencje określają karty modeli. To nie jest aplikacja Android
ani komponent GGUF.

## Treści NSFW (odnotowanie rzeczowe)

Projekt jest wprost deklarowany przez autorów jako narzędzie do tworzenia
treści NSFW przeznaczonych dla dorosłych odbiorców (obrazy, wideo i krótkie
filmy z fikcyjnymi dorosłymi postaciami) — tak opisują go README i opis
w `package.json`. W samej paczce nie stwierdzono plików o nazwach
wskazujących na treści erotyczne; grafiki w `docs/media/` to według
`docs/media/CREDITS.md` zrzuty interfejsu i przykładowe zdjęcie przedmiotu.
Włączenie takiej funkcjonalności do Chat+ wiązałoby się z wymogami
weryfikacji wieku, moderacji i zasad sklepów z aplikacjami.

## Spis treści paczki (główne elementy)

- `src/` — 52 pliki (w tym `src/client/` 19); `tests/` — 30; `film/` — 20
  (pipeline filmu, w tym `film/upstream_h3studio/`); `docs/` — 18
  (w tym `docs/media/` 9 grafik, ok. 2,8 MB); `video/` — 16
  (workflow ComfyUI, `video/vendor/`); `scripts/` — 13; `LICENSES/` — 8;
  `backend/` — 6 (Python: serwer, gateway Qwen, workflow); `skills/` — 5;
  `market/` — 4; `locale/` — 2 (en, zh).
- Pliki w korzeniu: `README.md`, `README.en.md`, `LICENSE`, `NOTICE`,
  `AGENTS.md`, `CHANGELOG.md`, `package.json`, `package-lock.json`,
  `tsconfig.json`, `tsdown.config.ts`, `cordis.patch.yml`, `.npmrc`.
- Rozszerzenia: `.ts` 64, `.py` 29, `.md` 19, `.tsx` 15, `.mjs` 12,
  `.json` 12, `.txt` 9, `.js` 9, `.png` 7.

## Licencje i zależności (zweryfikowane z paczki)

- Kod wtyczki: Apache-2.0 (`LICENSE`, pole `license` w `package.json`).
- `NOTICE`: projekt pochodny od dsh-image-gen (Apache-2.0); dołączone
  komponenty m.in. MFLUX (MIT), node-semver (ISC), cross-spawn i zależności
  (MIT) — teksty w `LICENSES/`; klient dsh-comfyui (MIT) w `video/vendor/`,
  biblioteka kart postaci z minimax-h3-studio (MIT) w
  `film/upstream_h3studio/`.
- Media dokumentacji: część grafik CC BY-SA 3.0 (`docs/media/CREDITS.md`),
  osobno od licencji kodu.
- Wagi modeli (Qwen Image, MiniMax H3 i in.): poza paczką, licencje per model.

## Sekrety

- Pliki sekretopodobne (tylko nazwy): `.npmrc` w korzeniu paczki — treści
  nie czytano; przed ewentualnym umieszczeniem czegokolwiek z tej paczki
  w repo zweryfikować, czy plik nie zawiera tokenu rejestru npm.
  Innych plików typu `.env`/`.pem`/`.key`/credentials nie stwierdzono.

## Wkład do Chat+

Brak bezpośredniego wkładu: inny ekosystem (wtyczka desktopowa DSH,
TypeScript/Python), inna modalność (generowanie obrazu/wideo na GPU
desktopowym, dziesiątki GB wag), brak Androida i GGUF. Jedynie ogólne
wzorce produktowe (kolejka zadań generowania, galeria, presety, prywatność
galerii) mogłyby inspirować przyszły moduł obrazów — jako własna
implementacja, nie przez włączenie tego kodu. Deklarowane przeznaczenie
NSFW dodatkowo koliduje z dystrybucją Chat+ w sklepach bez weryfikacji wieku
i moderacji.

## Decyzja

**Odrzucić, priorytet 1/5.** Nie włączać do Chat+ ani nie budować zamiennika
na tym etapie. Ewentualny przyszły moduł generowania obrazów projektować
osobno, z własną oceną licencji modeli i wymogów treściowych.
