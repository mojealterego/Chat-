# h3-lora-porn — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu, nie rozpakowywano paczki. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `h3-lora-porn-master.zip` |
| SHA-256 | `c5ead412a905710493757e19aa632d3a421b78049f77a8c325e1702b94e372a0` |
| Rozmiar ZIP | 39 357 B (38,4 KiB) |
| Wpisy ZIP | 20 (17 plików, 3 katalogi) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 112 624 B (110,0 KiB) |
| Współczynnik kompresji (rozpakowane / skompresowane wpisy) | 3,13 |
| Korzeń w ZIP | `h3-lora-porn-master/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych, `..` (zip-slip) i symlinków; brak oznak bomby ZIP |
| Pliki wykonywalne / skrypty | 1 × `.sh` (`train.sh`); 6 × `.py` |
| Sekrety (tylko nazwy) | Brak plików o nazwach wskazujących na sekrety (`.env`, klucze, certyfikaty) |

## Co to jest

Zestaw skryptów w Pythonie do zbierania materiałów wideo z serwisów internetowych, wstępnego przetwarzania (wyodrębnianie klatek, warianty temporalne i frame-diff) oraz trenowania adaptera LoRA dla modelu wideo MiniMax H3, wraz z szablonami promptów i konfiguracją treningu (`train_config.yaml`). Zależności (`requirements.txt`): m.in. PyTorch, diffusers, transformers, peft, yt-dlp — środowisko desktopowe/GPU.

**NSFW:** paczka jest wprost ukierunkowana na generowanie treści dla dorosłych (deklarowany cel w README, źródła materiałów i prompty o charakterze NSFW). Odnotowano rzeczowo; treści nie opisywano.

## Licencja (zweryfikowana w pliku)

**Brak pliku licencji** w paczce (brak `LICENSE`/`COPYING`/`NOTICE`) i brak deklaracji licencji w README. Brak podstaw do włączenia kodu do Chat+.

## Główne katalogi i pliki

- Korzeń (13 plików, 100 864 B): `README.md`, `collect.py`, `preprocess.py`, `preprocess_enhanced.py`, `train_lora.py`, `train_video_lora.py`, `generate.py`, `train.sh`, `train_config.yaml`, `requirements.txt`, `candidates.json`, `candidate_videos.txt`, `redgifs_candidates.json`
- `prompts/` (3 pliki, 5 091 B) — szablony promptów
- `doc/` (1 plik, 6 669 B) — `candidates.md`

Rozszerzenia: `.py` ×6, `.txt` ×5, `.md` ×2, `.json` ×2, `.sh` ×1, `.yaml` ×1. Brak wag modeli, brak mediów.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Praktycznie żaden. To desktopowy pipeline treningowy dla modelu wideo (GPU, PyTorch), niezwiązany z czatem tekstowym ani inferencją GGUF na Androidzie. Ewentualny ogólny wzorzec „zbierz → przetwórz → trenuj adapter" nie wymaga tej paczki i da się opisać własnymi słowami. Dodatkowe obciążenia: brak licencji, pozyskiwanie materiałów ze źródeł NSFW (ryzyko praw autorskich i zgodności ze sklepem aplikacji).

## Decyzja i priorytet

- **Decyzja: odrzucić**
- **Priorytet: 1/5**
