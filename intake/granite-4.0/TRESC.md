# granite-4.0 — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `granite-4.0-language-models-main.zip` |
| SHA-256 | `ad2dfcc8e6f9b960d80d56c0da4203138c83f1b7e0418d296a2c6c1d3f765bb6` |
| Rozmiar ZIP | 330 064 B (0,31 MiB) |
| Wpisy ZIP | 20 (17 plików, 3 katalogi) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 1 556 809 B (1,48 MiB) |
| Korzeń w ZIP | `granite-4.0-language-models-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip), brak symlinków i oznak bomby ZIP |
| Pliki wykonywalne / wagi | Brak kodu i wag; dokumentacja, grafiki i 8 plików disclosure JSON w `disclosures/` |
| Sekrety (tylko nazwy) | Brak plików `.env`, kluczy i poświadczeń |

## Co to jest

IBM Granite 4.0 — lekkie, otwarte modele językowe (warianty micro, tiny, small; architektury dense, dense-hybrid i MoE-hybrid; wersje base i instruct), wielojęzyczne, z naciskiem na kod (w tym FIM), RAG, wywoływanie narzędzi (tool calling) i ustrukturyzowany JSON, projektowane do środowisk o ograniczonych zasobach. Paczka zawiera dokumentację i disclosure; wagi są na Hugging Face (kolekcja ibm-granite).

## Licencja (zweryfikowana w pliku)

- **Kod/dokumentacja:** `LICENSE` — **Apache License 2.0**.
- **Wagi modeli:** README deklaruje wprost, że wszystkie modele Granite 4.0 są publicznie wydane na **Apache 2.0**, z wolnym użyciem badawczym i komercyjnym. To najczystsza sytuacja licencyjna spośród paczek modelowych w tym intake — bez osobnych warunków wag.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Małe warianty micro/tiny w GGUF dobrze pasują do telefonu, a tool calling i JSON wspierają funkcje agentowe Chat+ bez ograniczeń licencyjnych. Wkład: pozycje katalogu modeli z szablonem czatu i formatem wywołań narzędzi wg dokumentacji IBM.

## Decyzja i priorytet

- **Decyzja: włączyć** (katalog modeli Granite 4.0 micro/tiny w GGUF; Apache 2.0 dla kodu i wag, z atrybucją/NOTICE)
- **Priorytet: 4/5**
