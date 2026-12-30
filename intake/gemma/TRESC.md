# gemma — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `gemma-main.zip` |
| SHA-256 | `24e425f41b944acad2c064286a88fbcac04df49fffde77c348a1360754137c2c` |
| Rozmiar ZIP | 872 084 B (0,83 MiB) |
| Wpisy ZIP | 287 (247 plików, 40 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 2 077 885 B (1,98 MiB) |
| Korzeń w ZIP | `gemma-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip), brak symlinków i oznak bomby ZIP |
| Pliki wykonywalne / wagi | Brak wag; 193 × `.py` (pakiet `gemma` na JAX), 12 notebooków Colab, dokumentacja |
| Sekrety (tylko nazwy) | Brak plików `.env`, kluczy i poświadczeń |

## Co to jest

Gemma (Google DeepMind) — rodzina otwartych wagowo modeli językowych opartych na badaniach Gemini. Paczka zawiera implementację pakietu PyPI `gemma` na JAX (trening/inferencja badawcza, notebooki), a nie wagi ani kod Android. Małe warianty Gemma są powszechnie dostępne w GGUF do llama.cpp.

## Licencja (zweryfikowana w pliku)

- **Kod w paczce:** `LICENSE` — **Apache License 2.0** (potwierdza też klasyfikator w `pyproject.toml`).
- **Wagi modeli Gemma:** obowiązują osobne **Gemma Terms of Use** wraz z polityką zakazanych zastosowań (Prohibited Use Policy) — nie ma ich w paczce i nie są to warunki Apache-2.0. Użycie komercyjne jest co do zasady dozwolone, ale wymaga akceptacji warunków, przekazywania ich dalej przy dystrybucji oraz przestrzegania zakazów; przed dodaniem wariantu do katalogu trzeba potwierdzić aktualne warunki dla konkretnej wersji modelu.

## Główne katalogi

- `gemma/` — 202 pliki, 1 357 615 B (pakiet JAX)
- `colabs/` — 10 plików, 556 810 B; `docs/` — 17 plików; `examples/` — 7 plików

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Kod JAX nie nadaje się do APK, ale małe modele Gemma w GGUF to silne pozycje katalogu lokalnego czatu (w tym warianty multimodalne). Wkład: pozycje katalogu z jasnym oznaczeniem warunków Gemma Terms, szablony promptu i parametry próbkowania. Dystrybucja wag wyłącznie po akceptacji warunków i z wymaganymi notami.

## Decyzja i priorytet

- **Decyzja: włączyć** (katalog małych modeli Gemma w GGUF, warunkowo po akceptacji Gemma Terms of Use i polityki zakazanych zastosowań; kodu JAX nie włączać)
- **Priorytet: 4/5**
