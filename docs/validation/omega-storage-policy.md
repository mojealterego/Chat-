# Omega Storage Policy — punkt 0.8

## Zakres

Polityka rozdziela niezmienne źródła i provenance od odtwarzalnych cache/build/test oraz od kwarantanny. Duże materiały binarne i wagi modeli nie mogą zostać przypadkowo zapisane jako zwykłe obiekty Git; kandydaci LFS muszą być pointerami z poprawnym SHA-256 i rozmiarem.

## Ustalone limity

| Klasa | Limit / retencja |
|---|---|
| pojedynczy śledzony plik | 50 MiB |
| cały śledzony checkout | 2 GiB |
| kandydat Git LFS | od 50 MiB |
| pointer LFS | maks. 4 KiB |
| source/provenance | immutable, bez automatycznego usuwania |
| cache | 14 dni, rebuildable |
| build | 7 dni, rebuildable |
| test | 30 dni, rebuildable |
| quarantine | 365 dni, review |

Polityka jest konfigurowalna wyłącznie w `supply-chain/storage-policy.json`; walidator nie wykonuje usuwania ani migracji danych.

## Weryfikacja

Uruchomiono:

```text
python3 tools/omega_storage_policy.py validate
python3 -m unittest tests.test_omega_storage_policy -v
```

Walidator sprawdza schemat polityki, dodatniość limitów, klasy retencji, brak brakujących tracked files, limit pojedynczego pliku, limit całkowity, zakazane rozszerzenia binarne oraz ścisły format pointera Git LFS. Aktualny checkout spełnia politykę: `PASS`.

Weryfikacja pełnego Android builda pozostaje niezależną bramką HIL opisaną w `docs/validation/omega-toolchain.md`.
