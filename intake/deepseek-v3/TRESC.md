# deepseek-v3 — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `DeepSeek-V3-main.zip` |
| SHA-256 | `bdcccb648680aecd23fe60fa03cd1a70d570c13676c3f27e66339d7967c128bf` |
| Rozmiar ZIP | 268 128 B (0,26 MiB) |
| Wpisy ZIP | 27 (20 plików, 7 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 396 227 B (0,38 MiB) |
| Korzeń w ZIP | `DeepSeek-V3-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip), brak symlinków i oznak bomby ZIP |
| Pliki wykonywalne / wagi | Brak wag; 5 plików `.py` inferencji serwerowej (`inference/model.py`, `kernel.py`, `generate.py`), dokumentacja i grafiki |
| Sekrety (tylko nazwy) | Brak plików `.env`, kluczy i poświadczeń |

## Co to jest

DeepSeek-V3 — duży model MoE 671B (37B aktywnych) z kodem inferencji na GPU (FP8, kernele CUDA/Triton). Paczka to dokumentacja plus referencyjna implementacja inferencji serwerowej; wag w paczce nie ma.

## Licencja (zweryfikowana w plikach)

- **Kod:** `LICENSE-CODE` — **MIT**.
- **Wagi modelu:** `LICENSE-MODEL` — **DeepSeek License Agreement v1.0** (osobna umowa modelowa, nie MIT): szerokie prawa użycia i dystrybucji, ale z ograniczeniami odpowiedzialnego użycia (zakazane zastosowania, obowiązki przy redystrybucji). Warunki wag obowiązują niezależnie od licencji kodu.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Model 671B nie działa na telefonie, a kod inferencji jest serwerowy/GPU. Jedyny sensowny wkład to opcjonalny backend zdalny (API zgodne z OpenAI) jako alternatywa dla modeli lokalnych oraz referencja architektury MoE/MLA przy wyborze mniejszych modeli. Małe destylaty z rodziny R1 pokrywa osobna paczka DeepSeek-R1.

## Decyzja i priorytet

- **Decyzja: referencja** (ewentualny backend API; kodu inferencji ani wag nie włączać do APK; przy użyciu wag obowiązuje DeepSeek License Agreement)
- **Priorytet: 2/5**
