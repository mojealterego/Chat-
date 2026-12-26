# APK stamp-certificate sidecars — inventory and verification

## Aktualny stan zbioru

Repozytorium przechowuje **36** binarnych sidecarów split APK w `apkm/stamp-sidecars/`. Każdy z 10 plików z bieżącego uploadu został odczytany bezpośrednio; każdy ma 32 bajty i identyczny payload z poprzednimi 20.

- Embedded digest bytes: `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`
- SHA-256 każdego 32-bajtowego payloadu: `1d9c2a02a93816ff5c7ae64f9aad02c23de49dc514620db1a7ad624d2a83679c`
- Liczba plików: **36/36**
- Długość: **32/32 bajty**
- Unikalne payloady: **1**
- Git blob SHA-1 wspólnego payloadu: `02528b56d9e8e188cbeb90223515e44d12be0e41`

Maszynowy indeks: [stamp-sidecars/index.json](../../apkm/stamp-sidecars/index.json).

## Nowa partia — 10 plików

- `split_config.ja-stamp-cert-sha256`
- `split_config.iw-stamp-cert-sha256`
- `split_config.it-stamp-cert-sha256`
- `split_config.in-stamp-cert-sha256`
- `split_config.hu-stamp-cert-sha256`
- `split_config.hi-stamp-cert-sha256`
- `split_config.hdpi-stamp-cert-sha256`
- `split_config.fr-stamp-cert-sha256`
- `split_config.fi-stamp-cert-sha256`
- `split_config.et-stamp-cert-sha256`

Nazwy źródłowe zachowano bez normalizacji, w tym kod `iw`.

## Pełny indeks 36 plików

- `split_config.et-stamp-cert-sha256`
- `split_config.fi-stamp-cert-sha256`
- `split_config.fr-stamp-cert-sha256`
- `split_config.hdpi-stamp-cert-sha256`
- `split_config.hi-stamp-cert-sha256`
- `split_config.hu-stamp-cert-sha256`
- `split_config.in-stamp-cert-sha256`
- `split_config.iw-stamp-cert-sha256`
- `split_config.it-stamp-cert-sha256`
- `split_config.ja-stamp-cert-sha256`
- `split_config.ko-stamp-cert-sha256`
- `split_config.ldpi-stamp-cert-sha256`
- `split_config.mdpi-stamp-cert-sha256`
- `split_config.ms-stamp-cert-sha256`
- `split_config.nl-stamp-cert-sha256`
- `split_config.pl-stamp-cert-sha256`
- `split_config.pt-stamp-cert-sha256`
- `split_config.ru-stamp-cert-sha256`
- `split_config.sv-stamp-cert-sha256`
- `split_config.th-stamp-cert-sha256`
- `split_config.tr-stamp-cert-sha256`
- `split_config.tvdpi-stamp-cert-sha256`
- `split_config.uk-stamp-cert-sha256`
- `split_config.vi-stamp-cert-sha256`
- `split_config.x86_64-stamp-cert-sha256`
- `split_config.x86-stamp-cert-sha256`
- `split_config.xhdpi-stamp-cert-sha256`
- `split_config.xxhdpi-stamp-cert-sha256`
- `split_config.xxxhdpi-stamp-cert-sha256`
- `split_config.zh-stamp-cert-sha256`

## Szósty? Nie — czwarty upload: 6 plików (2026-12-26)

- `split_config.ar-stamp-cert-sha256`
- `split_config.arm64_v8a-stamp-cert-sha256`
- `split_config.armeabi_v7a-stamp-cert-sha256`
- `split_config.de-stamp-cert-sha256`
- `split_config.en-stamp-cert-sha256`
- `split_config.es-stamp-cert-sha256`

Wszystkie sześć plików ma 32 bajty i identyczny payload z poprzednimi 30. Zaktualizowano inwentarz do 36 pozycji i sklasyfikowano splity według języka, gęstości oraz ABI.

## Historia przyjęcia

| Partia | Liczba | Status |
|---|---:|---|
| Poprzednia, wcześniej audytowana | 10 | Zachowana bez zmian |
| 2026-12-25 — poprzedni upload | 10 | Zachowana bez zmian |
| 2026-12-25 — bieżący upload | 10 | Dodana w tej aktualizacji |
| 2026-12-26 — nowy upload | 6 | Zachowana bez zmian |
| **Razem** | **36** | **Wspólny payload** |

## Granice weryfikacji

Walidator sprawdza kanoniczne nazwy, regularność katalogu i plików, brak symlinków, długość 32 bajtów, identyczność bajtów, SHA-256 payloadu, unikalność nazw i zgodność katalogu z indeksem. Testy obejmują również typy danych indeksu (bool nie może podszywać się pod integer), brakujące pliki, dodatkowe pliki, podmienione payloady oraz symlink samego katalogu.

Wynik potwierdza wyłącznie format sidecarów i zgodność między splitami. **Nie** potwierdza APK signing block, CMS signature, certyfikatu podpisującego, tożsamości signera, zaufania do certyfikatu ani powiązania tych danych z kryptograficznie zweryfikowanym APK. Do weryfikacji podpisu właściwych APK użyj Android Build Tools, np. `apksigner verify --verbose --print-certs`.

Sidecary są artefaktami uzupełniającymi. Nie są wpisami payloadów `MANIFEST.MF` pakietu APKM i nie zmieniają wyniku audytu 39/40 payloadów (brak `base.apk`).

## Ochrona regresyjna

Test `tests/test_apk_stamp_sidecar_index.py` jest częścią standardowego odkrywania unittest: `python3 -m unittest discover -s tests -v`. Weryfikuje pełny zbiór 36 plików w checkoutcie i odrzuca brakujące/dodatkowe pliki, błędny indeks, duplikaty, uszkodzone bajty, plik lub katalog będący symlinkiem.
