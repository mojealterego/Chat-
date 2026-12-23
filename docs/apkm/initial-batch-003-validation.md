# Partia 003 — dowody weryfikacji

## Kontrole 16 nowych APK

| Kontrola | Wynik |
|---|---:|
| Manifest binarny: package/version/minSdk/hasCode/split | 16/16 PASS |
| Nazwa pliku zgodna z manifest split | 16/16 PASS |
| ZIP CRC | 16/16 OK |
| Duplikaty i niebezpieczne ścieżki ZIP | 0 |
| Stamp SHA-256 o długości 32 B i wspólny fingerprint | 16/16 PASS |
| Strukturalny blok APK Signature Scheme | 16/16 obecny |
| ELF ABI dla ARM64/ARMv7 | 22/22 PASS |
| Rastery hdpi PNG/WebP | 126/126 decode |
| DEX w splitach konfiguracyjnych | 0 |

## Kontrole połączonego zestawu

- 36/36 splitów przeszło indywidualny audyt strukturalny.
- 36/36 unikalnych identyfikatorów manifestu.
- 25/25 locale, 7/7 splitów gęstości DPI i 4/4 ABI zgodne z listą `info.json`.
- 44/44 bibliotek natywnych: poprawny ELF ABI, `GNU_STACK RW`, `GNU_RELRO`, `BIND_NOW`.
- Nazwy 11 bibliotek i zestawy `DT_NEEDED` są zgodne między arm64-v8a, armeabi-v7a, x86 i x86_64.
- Fingerprint stamp: `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`.

Audyt wykonano lokalnie na otrzymanych APK: parser binarnego Android XML, Python `zipfile`/CRC, SHA-256, Pillow do dekodowania obrazów i GNU `readelf` do nagłówków/program headers/dynamic tags. Nie deklaruję uruchomienia `apksigner`, Gradle, Android SDK ani testów emulatorowych — tych narzędzi/komponentów nie ma w tym środowisku, a `base.apk` nie dostarczono.

**Release gate: INCOMPLETE** pomimo przejścia 36 indywidualnych splitów. Brak pliku bazowego jest błędem grupowym i pozostaje fail-closed.
