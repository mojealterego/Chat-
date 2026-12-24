# Rejestr splitów APK — partie 001, 002 i 003

## Stan zestawu

| Właściwość | Wynik |
|---|---|
| Package | `com.openai.chatgpt` |
| Wersja | `1.2026.321` (`versionCode 2632129`) |
| minSdkVersion | 32 (Android 12L+) |
| Splity konfiguracyjne | 36 |
| Audyt indywidualny | 36 PASS / 0 WARN / 0 ERROR |
| Unikalne split identity | 36/36 |
| Wspólny stamp SHA-256 | `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d` |
| Locale | 25/25 |
| Density | 7/7 |
| ABI | 4/4 |
| base.apk | **BRAK** |
| Kompletność zestawu instalacyjnego | **INCOMPLETE** |

Łączny rozmiar otrzymanych splitów: **99 838 024 B** bez base APK. Partia 003 dodała 16 plików o rozmiarze **43,665,892 B**.

## Skład partii

- **001:** 10 splitów — `tr`, `tvdpi`, `uk`, `vi`, `x86`, `x86_64`, `xhdpi`, `xxhdpi`, `xxxhdpi`, `zh`.
- **002:** 10 splitów — `ko`, `ldpi`, `mdpi`, `ms`, `nl`, `pl`, `pt`, `ru`, `sv`, `th`.
- **003:** 16 splitów — 13 locale (`ar`, `de`, `en`, `es`, `et`, `fi`, `fr`, `hi`, `hu`, `in`, `it`, `iw`, `ja`), `hdpi` oraz ABI `arm64-v8a` i `armeabi-v7a`.

## Weryfikacja ABI

Wszystkie cztery splity ABI dostarczają ten sam zestaw 11 nazw bibliotek. Klasy i maszyny ELF odpowiadają deklarowanym architekturom. Zestawy `DT_NEEDED` są zgodne między ABI. 44/44 bibliotek przechodzą sprawdzenia `GNU_STACK RW`, `GNU_RELRO` i `BIND_NOW`. `libcapture.so` oraz `libdatastore_shared_counter.so` nie deklarują `DT_SONAME` w żadnym ABI — to notatka dotycząca metadanych buildu.

## Ulepszenia Chat+ w tej partii

1. Naprawiono klasyfikację splitów ABI zapisanych w manifestach jako `arm64_v8a` i `armeabi_v7a`; są normalizowane do `arm64-v8a` i `armeabi-v7a`.
2. Rozszerzono testy o nowe locale i oba warianty pisowni identyfikatorów ABI.
3. Audyt przekrojowy porównuje zestawy bibliotek dla wszystkich dostępnych ABI, a nie tylko x86/x86_64.
4. Uzupełniono indeks SHA-256 i testy zgodności oczekiwanych języków, gęstości i architektur.
5. Zmieniono launcher Chat+ na własny symbol C+ (cyan–blue–violet) wraz z monochromatycznym adaptive icon i źródłowym SVG. Nie użyto znaku OpenAI.

## Granice zmian

Przekazane APK są skompilowanymi splitami konfiguracji pakietu `com.openai.chatgpt`, a nie kodem źródłowym Chat+. Nie zawierają DEX i bez `base.apk` nie da się ich połączyć i uruchomić. Oryginalne binaria pozostają bez zmian. Chat+ ma odrębny application ID, własne ikony i zasoby źródłowe.

Doprecyzowanie: podpis CMS/PKCS#7 pliku `APKMIRRO.SF` został kryptograficznie zweryfikowany z osadzonym certyfikatem APKMirror; nie walidowano zaufanego łańcucha certyfikacji i nie uruchomiono `apksigner` na APK. Nie deklarujemy instalacji ani testów emulatorowych.


## META-INF reconciliation

The supplied `MANIFEST.MF` and `APKMIRRO.SF` declare 40 payload entries: the 36 indexed configuration splits plus `base.apk`, `icon.png`, `info.json`, and `APKM_installer.url`. All 40 names reconcile. The manifest confirms that the original set expects `base.apk`, but does not contain its bytes. Therefore `base_apk_received=false` remains correct and the release gate remains **INCOMPLETE**.

The detached PKCS#7 signature verifies against the embedded certificate; all 40 manifest-section digests, the whole-manifest digest, and main-attributes digest match. The signer certificate is APKMirror.com, not OpenAI. Certificate trust was not validated. Individual payload digests remain unchecked until the actual APK and auxiliary files are supplied.
