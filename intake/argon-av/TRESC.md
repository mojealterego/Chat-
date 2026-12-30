# argon-av — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu, nie rozpakowywano paczki ani zagnieżdżonych archiwów. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `ARGON_AV_ZRODLA_TESTY_DOKUMENTACJA_2026-11-15.zip` |
| SHA-256 | `843e53af1984ac1c486b3adb905f463f6323218c5f0082aa6511a256f8bb7824` |
| Rozmiar ZIP | 14 857 856 B (14,17 MiB) |
| Wpisy ZIP | 247 (247 plików, 0 wpisów katalogowych) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 15 791 279 B (15,06 MiB) |
| Współczynnik kompresji | 1,07 (dominują zagnieżdżone ZIP-y i media) |
| Korzeń w ZIP | `ARGON_AV_ODZYSKANE_2026-11-15/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych, `..` (zip-slip) i symlinków; brak oznak bomby ZIP na poziomie zewnętrznym. **6 zagnieżdżonych ZIP-ów** (łącznie 12 615 953 B) — ich wnętrza nie inwentaryzowano w tym przebiegu |
| Pliki wykonywalne / skrypty | Brak binariów; 1 × `.sh` (`gpu/bootstrap_cuda_host.sh`), 83 × `.py` |
| Sekrety (tylko nazwy) | Brak plików o nazwach wskazujących na sekrety |

## Co to jest

Zbiór odzyskanych plików własnego projektu ARGON-OMEGA / NOEVARIS (wg `START_TUTAJ.md`: zebrany 2026-11-15 z wcześniejszej paczki integracyjnej): kod Pythona, testy, dokumentacja, logi weryfikacji, manifesty SHA-256 oraz syntetyczne materiały AV (MP4/WAV/PNG). Dokumentacja w paczce uczciwie zaznacza granice: materiały wideo są syntetycznymi demonstracjami, brak produkcyjnych checkpointów modeli i potwierdzenia GPU; `omega_fusion/` nie jest samodzielny (zależy od komponentów nieobecnych w paczce).

**NSFW:** komponent NOEVARIS jest w dokumentacji określany jako wariant „uncensored/abliterated/NSFW", a paczka zawiera dokumenty źródłowe o usuwaniu wektorów odmowy z modeli oraz profil metadanych `ADULT_18_PLUS`. Odnotowano rzeczowo; treści nie opisywano. Ten kierunek (omijanie zabezpieczeń modeli) nie powinien wchodzić do Chat+.

## Licencja (zweryfikowana w pliku)

**Brak pliku licencji** w paczce (brak `LICENSE`/`COPYING`/`NOTICE`). Wygląda na materiał własny właściciela, ale bez jawnej licencji/pochodzenia części dokumentów źródłowych (PDF) nie należy włączać zawartości 1:1.

## Główne katalogi

- `components/argon_noevaris/` — 233 pliki, 15 704 389 B, w tym:
  - `original_archives/` — 6 zagnieżdżonych ZIP-ów historycznych wydań, 12 615 953 B (największy 7 415 378 B)
  - `demo_outputs/` — 15 plików, 1 308 939 B (syntetyczne MP4/WAV/PNG/JSON, m.in. transport 8K 1 215 789 B)
  - `source_documents/` — 4 PDF, 856 822 B
  - `repo_overlay/` — 52 pliki, 329 556 B (kod i testy)
  - `docs/` — 22 pliki, 254 418 B; `tools/` — 31 plików, 131 475 B
  - `verification/` — 94 pliki (głównie logi), 91 164 B; `integration/` — 2 pliki
  - pliki: `README.md`, `MANIFEST.json`, `SHA256SUMS.txt`, `requirements-argon.txt`
- `omega_fusion/` — 5 plików `.py`, 15 934 B (most CLI, niesamodzielny)
- `evidence/` — 5 plików, 6 870 B (logi/JSON dowodowe)
- `docs/` — 2 pliki, 5 381 B
- Korzeń (2 pliki, 58 705 B): `START_TUTAJ.md`, `ODZYSKANIE_SHA256.json`

Rozszerzenia: `.py` ×83, `.log` ×79, `.json` ×30, `.md` ×27, `.pdf` ×8, `.mp4` ×6, `.zip` ×6, pozostałe pojedyncze.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Bezpośredni kod: żaden (Python desktopowy/GPU, generacja AV, brak checkpointów). Użyteczne jako wzorce do własnego napisania: manifest integralności SHA-256 dla pobieranych modeli GGUF, bramki akceptacji (gates) i macierz pokrycia, adapter checkpointu działający w trybie fail-closed, bezpieczna inspekcja plików wag przed użyciem, atomowy zapis pobranych plików z przypiętą rewizją i znaną sumą kontrolną. To dobre praktyki dla menedżera modeli w Chat+, niezależne od treści NSFW/abliteracji, którą należy odrzucić.

## Decyzja i priorytet

- **Decyzja: własny zamiennik** (tylko wzorce integralności/bramek/fail-closed; kodu, archiwów historycznych i komponentu NSFW nie włączać)
- **Priorytet: 2/5**
