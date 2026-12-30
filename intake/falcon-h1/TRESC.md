# falcon-h1 — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `Falcon-H1-main.zip` |
| SHA-256 | `65d2d1e4c4ba7fbdc61cbbd9c851a18687f7955718a411e342758f39ba4c60fa` |
| Rozmiar ZIP | 2 317 575 B (2,21 MiB) |
| Wpisy ZIP | 23 (18 plików, 5 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 2 510 415 B (2,39 MiB) |
| Korzeń w ZIP | `Falcon-H1-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip), brak symlinków i oznak bomby ZIP |
| Pliki wykonywalne / wagi | Brak kodu i wag; dokumentacja `docs/` (14 plików, głównie grafiki) i README |
| Sekrety (tylko nazwy) | Brak plików `.env`, kluczy i poświadczeń |

## Co to jest

Falcon-H1 (TII, Zjednoczone Emiraty Arabskie) — rodzina hybrydowych modeli językowych (Mamba + Transformer) 0.5B, 1.5B, 1.5B-Deep, 3B, 7B, 34B, projektowanych tak, by dorównywać modelom ok. 2× większym; silne tłumaczenie zero-shot i podążanie za instrukcjami. README deklaruje formaty GGUF i HF, uruchomienie na CPU/GPU oraz integracje z llama.cpp, MLX i SGLang. Paczka zawiera tylko dokumentację — wagi są na Hugging Face.

## Licencja (zweryfikowana w paczce)

- **W paczce nie ma pliku LICENSE** ani deklaracji licencji w README — kodu/dokumentacji z paczki nie kopiować.
- **Wagi modeli:** warunki trzeba zweryfikować na kartach modeli Hugging Face (kolekcja tiiuae/falcon-h1) przed dodaniem do katalogu Chat+; paczka sama licencji wag nie określa.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Małe warianty 0.5B–3B w GGUF z obsługą w llama.cpp to atrakcyjne pozycje katalogu dla słabszych telefonów i zadań tłumaczeniowych, o ile licencja wag na to pozwala. Wkład ogranicza się do katalogu modeli i szablonów promptu; dokumentacji z paczki nie włączamy.

## Decyzja i priorytet

- **Decyzja: referencja** (warunkowo włączyć małe warianty GGUF do katalogu po weryfikacji licencji wag na Hugging Face; bez pliku LICENSE nic z paczki nie kopiować)
- **Priorytet: 4/5**
