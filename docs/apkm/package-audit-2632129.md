# APKM 1.2026.321 — pełny audyt zawartości folderu

## Zakres

Audyt obejmuje cały aktualnie dostarczony folder **APKM**: 36 splitów APK, `info.json`, `icon.png`, `APKM_installer.url` oraz trzy pliki `META-INF`. Folder `APK` nie jest objęty tym raportem — jego pliki zostaną ocenione osobno po otrzymaniu.

Oryginalne binaria nie zostały zmodyfikowane.

## Wynik ogólny

| Element | Oczekiwane | Otrzymane / sprawdzone | Wynik |
|---|---:|---:|---|
| Pliki payload wskazane w MANIFEST.MF | 40 | 39 | 39 PASS, 1 brak |
| Splity APK | 36 | 36 | 36 PASS |
| Locale | 25 | 25 | 100% |
| Gęstości DPI | 7 | 7 | 100% |
| Architektury ABI | 4 | 4 | 100% |
| Digesty sekcji manifestu | 40 | 40 | PASS |
| Obrazy w splitach | 1 043 | 1 043 dekodowane | PASS |
| Biblioteki natywne | 44 | 44 sprawdzone statycznie | PASS |
| Pliki całego katalogu APKM | 43 | 42 | 1 brak |

**Jedyny brakujący payload: `base.apk`.** Ten plik jest jawnie wymieniony w podpisanym `MANIFEST.MF`; jego deklarowany SHA-1 to `Y6kIoRZfGO388MA10LnLKOOJ9IY=`. Nie otrzymałem jeszcze jego bajtów. W pozostałych 39 wpisach manifestu rzeczywiste SHA-1 zgadzają się z deklaracją, a obliczone SHA-256 zapisano w [pełnym indeksie audytu](../../apkm/package-audit-2632129.json).

## Identyfikacja wydania

| Pole | Wartość |
|---|---|
| Aplikacja | ChatGPT |
| Package ID | `com.openai.chatgpt` |
| Wersja | `1.2026.321` |
| Version code | `2632129` |
| Minimalne API | 32 — Android 12L+ |
| Data wydania w info.json | 2026-11-23 04:54:12 |
| APKM format | 5 |

Kontrakty z `info.json` zostały porównane z rzeczywistymi splitami: 25 języków, 4 architektury i 7 wartości DPI. Zestawy zgadzają się w 100%.

## META-INF — podpis i integralność

Oryginalne trzy pliki META-INF mają następujące SHA-256:

| Plik | Rozmiar | SHA-256 |
|---|---:|---|
| `MANIFEST.MF` | 2 943 B | `0ab63a55c82087447e9f9d9b55cc2125a2ea788595df3d114d53e9af3dda0be0` |
| `APKMIRRO.SF` | 3 064 B | `92c184bb271582fef0250c44e42858b61f41ff384507682b5fd4fc51773ee994` |
| `APKMIRRO.RSA` | 1 597 B | `e69395ef85d72b842eb48439def2981c21d7c6597200c29c03dcf02df2a1e3b2` |

- 40/40 nazw wpisów w MANIFEST.MF i .SF jest zgodnych.
- Digest całego manifestu oraz głównych atrybutów jest zgodny.
- 40/40 digestów poszczególnych sekcji jest zgodnych.
- Podpis CMS/PKCS#7 nad dokładnymi bajtami `APKMIRRO.SF`: **PASS**.
- Weryfikacja wykorzystuje certyfikat wbudowany w PKCS#7. Nie przeprowadzono walidacji zaufanego łańcucha certyfikacji.

Certyfikat wskazuje **APKMirror.com**, nie OpenAI: serial `1449ABD5`, SHA-256 fingerprint `7b1a6d25e5e8711a6e79283df10c648b47a420c4e5413c2c51351a8ca508de25`. To podpis dystrybucyjnych metadanych APKMirror. Nie należy utożsamiać go z certyfikatem podpisującym aplikację ChatGPT.

Manifest payload zawiera 40 pozycji: 36 splitów, `base.apk`, `icon.png`, `info.json`, `APKM_installer.url`. Poza nimi folder zawiera trzy osobne pliki kontrolne META-INF. W aktualnym uploadzie jest zatem 42/43 oczekiwanych plików.

## Audyt 36 splitów

Każdy APK przeszedł:

- odczyt binarnego AndroidManifest.xml i kontrolę package/version/minSdk/hasCode;
- zgodność nazwy pliku z identyfikatorem split;
- sprawdzenie ZIP CRC;
- kontrolę duplikatów, ścieżek niebezpiecznych i wpisów zaszyfrowanych;
- sprawdzenie struktury bloku podpisu APK i 32-bajtowego `stamp-cert-sha256`.

Wynik: **36/36 PASS**, jeden wspólny package/version, 36 unikalnych split identity, 36/36 bloków podpisu strukturalnie obecnych (12 288 B każdy) i ten sam stamp fingerprint `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`.

Obecność bloku podpisu i wspólnego stamp nie jest kryptograficznym potwierdzeniem certyfikatu aplikacji. Nie wykonano `apksigner verify`.

## Zasoby graficzne i DPI

| Split | Obrazy | Zdekodowane |
|---|---:|---:|
| ldpi | 162 | 162 |
| mdpi | 126 | 126 |
| hdpi | 126 | 126 |
| tvdpi | 251 | 251 |
| xhdpi | 126 | 126 |
| xxhdpi | 126 | 126 |
| xxxhdpi | 126 | 126 |
| **Razem** | **1 043** | **1 043** |

Nie znaleziono uszkodzonych PNG/WebP/JPEG/AVIF. Nie usuwałem identycznych lub zapasowych zasobów, ponieważ są elementami podpisanych splitów.

Dodatkowy `icon.png` z folderu APKM jest obrazem PNG 512×512 RGBA, w pełni nieprzezroczystym. To oryginalny znak źródłowej aplikacji, nie zasób Chat+. Chat+ zachowuje niezależny znak C+.

## Biblioteki natywne — Blue Team

| ABI | Biblioteki |
|---|---:|
| arm64-v8a | 11 |
| armeabi-v7a | 11 |
| x86 | 11 |
| x86_64 | 11 |
| **Razem** | **44** |

Klasa ELF i `e_machine` odpowiadają każdej architekturze. Zestawy 11 nazw bibliotek i listy `DT_NEEDED` są zgodne pomiędzy czterema ABI.

Statyczne zabezpieczenia:

- 44/44 `GNU_STACK RW` — stos bez uprawnień wykonywania;
- 44/44 `GNU_RELRO`;
- 44/44 `BIND_NOW/NOW`.

To statyczny audyt nagłówków i dynamicznych tagów ELF, nie analiza źródeł ani test runtime.

## Dodatkowe pliki APKM

- `info.json`: poprawny JSON; zawiera katalog 25 języków, czterech ABI, siedmiu wartości DPI i brak zadeklarowanych dodatkowych capabilities.
- `APKM_installer.url`: zwykły skrót internetowy wskazujący `https://www.apkmirror.com/installer`; link nie był uruchamiany.
- `icon.png`: poprawny obraz 512×512; zachowany wyłącznie jako zasób oryginalnej paczki.

## Ulepszenia narzędzi Chat+

- Audyt META-INF obsługuje kontrolę dokładnych bajtów CRLF bez normalizacji podpisanych danych.
- Dodano walidację nazw wpisów i ochronę przed path traversal.
- Hashowanie payloadów jest strumieniowe, z limitem rozmiaru i równoległym SHA-1/SHA-256.
- Status jest jednoznaczny: `METADATA_ONLY`, `INCOMPLETE` albo `PASS`.
- Brak `base.apk` jest wykrywany jako niekompletność, a nie ukrywany pod statusem PASS.
- Raport zapisuje rozliczenie wszystkich 40 pozycji manifestu.

## Granice i status

**Release gate: INCOMPLETE.** Nie można złożyć i uruchomić oryginalnej paczki bez `base.apk`. Nie zmieniano żadnego podpisanego payloadu ani plików META-INF. Nie wykonano kryptograficznej weryfikacji podpisów APK przez Android `apksigner`, instalacji ani testu urządzeniowego.

Wszystkie aktualnie otrzymane pliki APKM są zinwentaryzowane. Kolejne pliki z folderu APK będą stanowiły osobny zakres audytu.
