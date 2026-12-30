# axolotl — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu, nie rozpakowywano paczki do uruchomienia. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `axolotl-main.zip` |
| SHA-256 | `9dc68dcaae12ced2a79887601b592991b775310fa2a69c4acd303715d5649f96` |
| Rozmiar ZIP | 7 431 613 B (7,09 MiB) |
| Wpisy ZIP | 2 807 (2 422 pliki, 385 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 20 772 564 B (19,81 MiB) |
| Współczynnik kompresji | 3,03 |
| Korzeń w ZIP | `axolotl-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip); brak oznak bomby ZIP. 1 symlink: `CLAUDE.md` — nie podążać za symlinkami |
| Pliki wykonywalne / skrypty | Brak binariów i wag modeli; 1 721 × `.py`, 19 × `.sh` |
| Sekrety (tylko nazwy) | Brak plików `.env`, kluczy i poświadczeń |

## Co to jest

Axolotl — framework do fine-tuningu LLM (Python ≥ 3.12, PyTorch, Transformers, PEFT, TRL): konfiguracje YAML, LoRA/QLoRA, przygotowanie datasetów, trening i ewaluacja modeli na GPU/desktopie lub w chmurze. `pyproject.toml` deklaruje m.in. `torch`, `transformers==5.22.0`, `peft==0.21.2`, `trl==1.17.1`.

## Licencja (zweryfikowana w plikach)

Główny `LICENSE` — **Apache License 2.0**. Wyjątki w podkatalogach: `src/axolotl/integrations/LICENSE.md` (Axolotl Community License Agreement), `src/axolotl/integrations/cut_cross_entropy/LICENSE` (licencja Apple), `grokfast` (MIT), vendored PRM z Hugging Face TRL (Apache-2.0, z `NOTICE`). Ewentualne użycie kodu tylko z części Apache-2.0, z atrybucją; integracje o osobnych licencjach wykluczone.

## Główne katalogi

- `src/` — 919 plików, 8 160 603 B (kod frameworka)
- `tests/` — 830 plików, 7 842 911 B
- `examples/` — 386 plików, 1 110 720 B (konfiguracje treningów)
- `docs/` — 84 pliki, 1 357 445 B
- `image/`, `packages/`, `scripts/`, `.github/` — grafiki, pakiety pomocnicze, skrypty, CI

Rozszerzenia: `.py` ×1 721, `.yaml` ×198, `.yml` ×159, `.md` ×117, `.qmd` ×66.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Trening nie odbędzie się na telefonie (GPU, PyTorch, rozmiar), więc kodu nie włączamy do APK. Wartość jest poza urządzeniem: Chat+ może eksportować rozmowy/preferencje jako dataset (za zgodą użytkownika), a Axolotl na komputerze/serwerze wytrenuje LoRA/adapter do modelu bazowego, który potem wraca do Chat+ jako GGUF/adapter. Konfiguracje z `examples/` to wzorzec formatu takiego eksportu i receptur treningu.

## Decyzja i priorytet

- **Decyzja: referencja** (narzędzie zewnętrzne do fine-tuningu poza urządzeniem; kodu nie włączać do APK, integracje o osobnych licencjach wykluczone)
- **Priorytet: 3/5**
