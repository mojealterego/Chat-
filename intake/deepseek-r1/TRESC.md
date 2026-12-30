# deepseek-r1 — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `DeepSeek-R1-main.zip` |
| SHA-256 | `b3c55f618f1849b56fde571b4c365d697d9853a29c429b76278101a4bded845a` |
| Rozmiar ZIP | 1 506 451 B (1,44 MiB) |
| Wpisy ZIP | 9 (5 plików, 4 katalogi) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 2 129 136 B (2,03 MiB) |
| Korzeń w ZIP | `DeepSeek-R1-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip), brak symlinków i oznak bomby ZIP |
| Pliki wykonywalne / wagi | Brak kodu i wag modeli; tylko README, raport PDF (1,33 MB), grafika benchmarków i workflow GitHub |
| Sekrety (tylko nazwy) | Brak plików `.env`, kluczy i poświadczeń |

## Co to jest

DeepSeek-R1 — rodzina modeli rozumujących (reasoning) trenowanych RL: pełny R1 i R1-Zero (671B MoE, 37B aktywnych, kontekst 128K) oraz sześć gęstych modeli destylowanych z R1 na bazach Qwen i Llama (1.5B, 7B, 8B, 14B, 32B, 70B). Paczka zawiera wyłącznie dokumentację i raport techniczny; wagi pobiera się z Hugging Face.

## Licencja (zweryfikowana w pliku)

- **Kod/dokumentacja w paczce:** `LICENSE` — **MIT** (Copyright DeepSeek).
- **Wagi modeli:** nie ma ich w paczce. README oznacza repozytorium licencją MIT, ale przed dodaniem konkretnego wariantu do katalogu Chat+ trzeba zweryfikować kartę modelu na Hugging Face — modele destylowane opierają się na bazach Qwen i Llama, których warunki mogą obowiązywać dodatkowo dla danego wariantu.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Pełny 671B nie nadaje się na telefon, ale destylaty 1.5B–14B w GGUF to jedne z najlepszych małych modeli rozumujących do lokalnego czatu (matematyka, kod, analiza krok po kroku). Wkład: pozycje w katalogu modeli z oznaczeniem „reasoning", szablon promptu z sekcją myślenia i ustawienia próbkowania wg README. Sam kod z paczki nie jest potrzebny.

## Decyzja i priorytet

- **Decyzja: włączyć** (katalog modeli destylowanych 1.5B–14B w GGUF; każdy wariant po weryfikacji karty modelu i warunków bazy Qwen/Llama; pełny 671B tylko jako ewentualny backend API)
- **Priorytet: 4/5**
