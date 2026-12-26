# APK stamp-certificate sidecars — inventory and verification

## Stan zbioru — 2026-12-26

Repozytorium zawiera **36** binarnych sidecarów w `apkm/stamp-sidecars/`. Wszystkie nazwy z czterech partii są ujęte w jednym indeksie maszynowym.

- Liczba: **36/36**
- Długość każdego pliku: **32 bajty**
- Unikalne payloady: **1**
- Embedded digest: `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`
- SHA-256 32-bajtowego payloadu: `1d9c2a02a93816ff5c7ae64f9aad02c23de49dc514620db1a7ad624d2a83679c`
- Wspólny Git blob SHA-1: `02528b56d9e8e188cbeb90223515e44d12be0e41`

Indeks: [stamp-sidecars/index.json](../../apkm/stamp-sidecars/index.json).

## Klasy splitów odczytane ze struktury APK

| Klasa | Liczba | Identyfikatory |
|---|---:|---|
| Język | 25 | ar, de, en, es, et, fi, fr, hi, hu, in, iw, it, ja, ko, ms, nl, pl, pt, ru, sv, th, tr, uk, vi, zh |
| Gęstość ekranu | 7 | ldpi, mdpi, hdpi, tvdpi, xhdpi, xxhdpi, xxxhdpi |
| ABI | 4 | arm64_v8a, armeabi_v7a, x86, x86_64 |
| **Razem** | **36** | |

## Historia przyjęcia

| Partia | Liczba | Status |
|---|---:|---|
| Wcześniejsza partia | 10 | Zachowana bez zmiany bajtów |
| Upload 2026-12-25 — partia 2 | 10 | Zachowana bez zmiany bajtów |
| Upload 2026-12-25 — partia 3 | 10 | Zachowana bez zmiany bajtów |
| Upload 2026-12-26 — partia 4 | 6 | Zachowana bez zmiany bajtów |
| **Razem** | **36** | **Wspólny payload** |

## Walidacja i zabezpieczenia

Walidator `tests/test_apk_stamp_sidecar_index.py` kontroluje:
- dokładną liczbę i zestaw nazw plików względem indeksu;
- kanoniczny wzorzec nazw oraz duplikaty bez rozróżniania wielkości liter;
- zwykły katalog i zwykłe pliki, bez akceptacji symlinków;
- ograniczony rozmiar odczytu, dokładnie 32 bajty na sidecar;
- zgodność embedded digest i SHA-256 całego payloadu;
- poprawny UTF-8/JSON, wersję schematu oraz dokładne typy liczbowe;
- brak plików dodatkowych i brak plików indeksowanych, których nie ma na dysku.

Uruchomienie w checkoutcie: `python3 -m unittest discover -s tests -v`.

## Granice dowodowe

Ten audyt potwierdza format sidecarów i zgodność między splitami. **Nie potwierdza** poprawności APK Signing Block, podpisu CMS, tożsamości signera ani zaufania do certyfikatu. Do kryptograficznej weryfikacji APK wymagane są właściwe pliki APK i Android Build Tools, np. `apksigner verify --verbose --print-certs file.apk`.

Sidecary są artefaktami uzupełniającymi, nie pozycjami payloadów `MANIFEST.MF`. Nie zmieniają stanu audytu APKM: **39/40** payloadów, brak `base.apk`.

Test checkout-bound i pełny build Androida nie zostały w tej sesji uruchomione. Nie oznaczam ich jako PASS.


## Production validator

The production command is:

```bash
python3 tools/apk_stamp_sidecars.py --index-dir apkm/stamp-sidecars --expected-count 36
python3 -m unittest tests.test_apk_stamp_sidecars tests.test_apk_stamp_sidecar_index -v
```

The index validator pins the sidecar directory with a no-follow descriptor, rejects duplicate JSON keys and malformed schemas, validates exact integer types, checks the disjoint batch and split-dimension partitions, compares the actual directory inventory to the index and validates each payload's 32-byte length, embedded digest and SHA-256. Report files are written atomically with mode 0600. A local staging mirror passed the focused suite (29/29); checkout-bound execution remains NOT RUN.
