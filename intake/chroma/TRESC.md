# chroma — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu, nie rozpakowywano paczki do uruchomienia. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `chroma-main.zip` |
| SHA-256 | `880c0e76ad0bf1108ecd147c06b17615c44adc177fc89ff24ab6bb9edd6d9aea` |
| Rozmiar ZIP | 23 837 856 B (22,73 MiB) |
| Wpisy ZIP | 2 676 (2 188 plików, 488 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 47 982 855 B (45,76 MiB) |
| Współczynnik kompresji | 2,06 |
| Korzeń w ZIP | `chroma-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip); brak oznak bomby ZIP. 2 symlinki: `docs/mintlify/CLAUDE.md`, `rust/types/idl` — nie podążać za symlinkami |
| Pliki wykonywalne / skrypty | Brak binariów i wag modeli; 762 × `.rs`, 251 × `.py`, 232 × `.ts`, skrypty `.sh` w `bin/` |
| Sekrety (tylko nazwy) | `clients/new-js/.env.example` (szablon) i grafika `docs/mintlify/images/sync/github_secret_key.png`; treści sekretów nie pobierano |

## Co to jest

Chroma — otwarta infrastruktura danych dla AI: baza wektorowa z wyszukiwaniem hybrydowym i pełnotekstowym, klient Python (`chromadb`) i JavaScript, tryb client-server oraz Chroma Cloud. Rdzeń w Rust, warstwy Python/TypeScript/Go, embeddingi m.in. przez ONNX Runtime i tokenizers.

## Licencja (zweryfikowana w plikach)

Główny `LICENSE` oraz licencje klientów JS — **Apache License 2.0**. Włączenie kodu prawnie możliwe przy zachowaniu atrybucji/NOTICE, ale patrz decyzja niżej.

## Główne katalogi

- `rust/` — 928 plików, 17 899 338 B (rdzeń bazy)
- `examples/` — 65 plików, 12 782 655 B
- `docs/` — 203 pliki, 9 825 400 B
- `chromadb/` — 250 plików, 2 879 224 B (klient/serwer Python)
- `clients/` — 339 plików, 1 847 078 B; `go/` — 146 plików; `sample_apps/` — 48 plików

Rozszerzenia: `.rs` ×762, `.py` ×251, `.ts` ×232, `.mdx` ×133, `.json` ×122, `.sql` ×100, `.go` ×100.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Bezpośrednio odpowiada potrzebie pamięci/RAG Chat+: kolekcje dokumentów, embeddingi, wyszukiwanie semantyczne i hybrydowe, metadane i filtrowanie. Cały serwer Chroma jest za ciężki na APK, więc na urządzeniu powstaje własny, lekki magazyn wektorów (SQLite + indeks ANN w Kotlinie) o API wzorowanym na Chroma (kolekcje, upsert, query, where), a opcjonalny backend może używać prawdziwej Chromy jako zależności Apache-2.0 poza APK. To też zgodny licencyjnie zamiennik dla odrzuconego MaxKB (GPL-3.0).

## Decyzja i priorytet

- **Decyzja: własny zamiennik** (lekki magazyn wektorów/RAG w Kotlinie wg modelu API Chroma; opcjonalnie prawdziwa Chroma jako backend poza APK)
- **Priorytet: 4/5**
