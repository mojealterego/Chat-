# Rejestr splitów APK — partie 001 i 002

## Wspólna tożsamość

| Właściwość | Wynik |
|---|---|
| Liczba otrzymanych splitów | 20 |
| Unikalne split identity | 20 |
| Package | com.openai.chatgpt |
| versionCode | 2632129 |
| minSdkVersion | 32 |
| stamp SHA-256 | 3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d |
| Audyt indywidualny | 20 PASS / 0 WARN / 0 ERROR |
| Kompletność zestawu | INCOMPLETE — brak base.apk |

Języki: ko, ms, nl, pl, pt, ru, sv, th, tr, uk, vi, zh.

Gęstości: ldpi, mdpi, tvdpi, xhdpi, xxhdpi, xxxhdpi.

ABI: x86, x86_64.

Nie otrzymano jeszcze base.apk, arm64-v8a ani armeabi-v7a. Nie zakładam, że nie istnieją — nie ma ich w przesłanych partiach.

## Ulepszenia procesu w repozytorium

- Audyt binarnego manifestu, ZIP/CRC, SHA-256, podpisowego bloku APK i tożsamości splitów.
- Klasyfikacja locale, density i ABI.
- Audyt ZIP path traversal, duplikatów ścieżek, kompresji i limitów rozpakowania.
- Dekodowanie rastrów PNG/WebP oraz wykrywanie identycznych payloadów.
- Fail-closed release gate kompletności zestawu.
- Walidator własnych tłumaczeń Androida: równość kluczy, nazwa produktu, placeholdery.
- Niezależne zasoby brandingu Chat+ i moduł Android o własnym application ID.

## Granica zmian

Podpisane APK pozostają niezmienione i nie są przedstawiane jako kod Chat+. Ich modyfikacja wymagałaby kompletnego zestawu, uprawnionych źródeł i ponownego podpisania. Chat+ otrzymuje własny build, namespace, zasoby oraz kod.
