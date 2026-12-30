# flux — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `flux-main.zip` |
| SHA-256 | `d7c81f2addf22c8be1472fcd198f881459f86cbd5e85ba43d66dd6dc023bf851` |
| Rozmiar ZIP | 38 368 323 B (36,59 MiB) |
| Wpisy ZIP | 78 (64 pliki, 14 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 38 635 447 B (36,85 MiB) |
| Korzeń w ZIP | `flux-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip), brak symlinków i oznak bomby ZIP |
| Pliki wykonywalne / wagi | Brak wag modeli; 35 × `.py` inferencji, a większość rozmiaru to grafiki przykładowe `assets/` (38,3 MB) |
| Sekrety (tylko nazwy) | Brak plików `.env`, kluczy i poświadczeń |

## Co to jest

FLUX.1 (Black Forest Labs) — modele generowania i edycji obrazu text-to-image (schnell, dev oraz warianty Fill/Canny/Depth/Redux/Kontext/Krea) z minimalnym kodem inferencji w Pythonie. Wag w paczce nie ma; modele pobiera się z Hugging Face i wymagają GPU.

## Licencja (zweryfikowana w plikach)

- **Kod w paczce:** `LICENSE` — **Apache License 2.0**.
- **Wagi FLUX.1 [schnell]:** `model_licenses/LICENSE-FLUX1-schnell` — **Apache 2.0** (użycie komercyjne dozwolone).
- **Wagi FLUX.1 [dev] i pochodne (Fill/Canny/Depth/Redux, LoRA):** `model_licenses/LICENSE-FLUX1-dev` — **FLUX.1 [dev] Non-Commercial License v1.1.1**: wyłącznie użytek niekomercyjny i nieprodukcyjny. Tych wag nie wolno włączyć do komercyjnego Chat+.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Generowanie obrazu na GPU nie pasuje do czatu GGUF na telefonie. Jedyna przyszła opcja to opcjonalny backend obrazowy oparty wyłącznie o FLUX.1 [schnell] (Apache 2.0) jako osobny proces serwerowy — decyzja odrębna, poza zakresem czatu. Wariantów [dev] nie używać komercyjnie.

## Decyzja i priorytet

- **Decyzja: odrzucić** (GPU/obraz poza zakresem czatu GGUF; wagi [dev] niekomercyjne; co najwyżej backend ze schnell Apache 2.0 w przyszłości)
- **Priorytet: 1/5**
