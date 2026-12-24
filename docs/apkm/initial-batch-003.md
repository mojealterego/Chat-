# Partia APK 003 — audyt per plik

## Wynik

- **16/16** nowych splitów przechodzi indywidualny audyt strukturalny: PASS; 0 WARN, 0 ERROR.
- 13 nowych locale: `ar`, `de`, `en`, `es`, `et`, `fi`, `fr`, `hi`, `hu`, `in`, `it`, `iw`, `ja`.
- 1 split gęstości: `hdpi`.
- 2 ABI: `arm64-v8a` i `armeabi-v7a`.
- Package `com.openai.chatgpt`, wersja `1.2026.321`, versionCode `2632129`, minSdkVersion `32`, `hasCode=false`.
- Wspólny stamp SHA-256: `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`.
- **Brak `base.apk`** nadal blokuje kompletność zestawu instalacyjnego.

## Inwentarz plików

| Plik | Manifest split | Typ | Bajty | SHA-256 | Status |
|---|---|---|---:|---|---|
| `split_config.ar.apk` | `config.ar` | locale | 1,990,866 | 7ef4ab73f397aa9b4950895c807af86a5b2f87e4e5a0649a44e6bb1b7600485a | PASS |
| `split_config.arm64_v8a.apk` | `config.arm64_v8a` | abi | 18,043,955 | 7461cc2fb0a1ff52957ac873ecf43790def73a30e057f8395d7c92dabcda3121 | PASS |
| `split_config.armeabi_v7a.apk` | `config.armeabi_v7a` | abi | 12,502,089 | 0938af2ee7eb0bf201cbbc401d2cc73d4113e2b1bcb1ee71106d7c975ec4fe46 | PASS |
| `split_config.de.apk` | `config.de` | locale | 827,602 | d9813add2789e7f58d3bfac4c6353aaea95fc7cb15a805ec54fa25fe7439de00 | PASS |
| `split_config.en.apk` | `config.en` | locale | 1,171,666 | 47b7ee7eb2eb179de9a0cea32ac595c4a45224ecf72b2551524da5107c1af27a | PASS |
| `split_config.es.apk` | `config.es` | locale | 1,310,930 | 95343c4ae26d29533816b0207a6af5b84d14acd7479b4e5e9d1b4c4bd53e57a0 | PASS |
| `split_config.et.apk` | `config.et` | locale | 774,354 | ed97cdd80bacf9704cc96bf696b8121b187639068ae8c4a033d53d0144961b92 | PASS |
| `split_config.fi.apk` | `config.fi` | locale | 794,834 | e4461e49ae533c7ee3f728d1c3dac15a211c9d7e9df933e261407cd0821c6705 | PASS |
| `split_config.fr.apk` | `config.fr` | locale | 1,384,658 | 8217352718768c1d2ca93061d036b3f2a8ce4010a50f056190b952a81a5e385a | PASS |
| `split_config.hdpi.apk` | `config.hdpi` | density | 222,910 | 6722f47b5f85656f3e10ca3f1a5c3fa3bb24ddb0b33f613b935c5163ea1da560 | PASS |
| `split_config.hi.apk` | `config.hi` | locale | 1,237,202 | eb60eb9258f2caae7ef03ae877954935b61bc6a47a9b92f3587c2c1aa2734d71 | PASS |
| `split_config.hu.apk` | `config.hu` | locale | 843,986 | 6c2b7fd6cc39cdbf18d5a7432a70867f5348f437825b6d0a41b9a59d1f90f48b | PASS |
| `split_config.in.apk` | `config.in` | locale | 774,354 | 1222f3753c842b820fb5ed91323abcdece2851a19e9a50eae74a15dec4cf8aee | PASS |
| `split_config.it.apk` | `config.it` | locale | 811,218 | 2162a9ccdc8df62405c4ca4848cf6e70baec874e9086fcd984f5b7d149836eb4 | PASS |
| `split_config.iw.apk` | `config.iw` | locale | 69,842 | 84d47e3d29369d1718b80465537b47e3d147762c110a3af8459dcfa79abf6a27 | PASS |
| `split_config.ja.apk` | `config.ja` | locale | 905,426 | 9ef8f6134d46bc4e117e3fe3e8ddb44043676dfab0dcba82930af01f2a3a8063 | PASS |

## Zasoby językowe i gęstość

Wszystkie 13 nowych splitów językowych mają poprawny manifest, `resources.arsc` i `stamp-cert-sha256`, bez DEX. Split `hdpi` zawiera 126 obrazów (37 PNG, 89 WebP), wszystkie 126 zostało poprawnie zdekodowanych; tabela zasobów ma 22 780 B. Nie przepakowywano i nie zmieniano podpisanych APK.

## ABI i bezpieczeństwo ELF

Każdy z dwóch nowych splitów ARM zawiera 11 bibliotek `.so`. Wszystkie 22 biblioteki mają poprawną klasę ELF i `e_machine` dla docelowego ABI. W połączonym zestawie czterech architektur występuje po 11 bibliotek, z tym samym zestawem nazw i odpowiadającymi sobie listami `DT_NEEDED`.

| ABI | Biblioteki | Łączny rozmiar payloadu .so |
|---|---:|---:|
| `arm64-v8a` | 11 | 17 932 216 B |
| `armeabi-v7a` | 11 | 12 376 236 B |
| `x86` | 11 | 21 033 640 B |
| `x86_64` | 11 | 19 960 768 B |

**Blue Team / ELF:** 44/44 bibliotek mają `GNU_STACK RW` (stos bez uprawnień wykonywania), `GNU_RELRO` i `BIND_NOW/NOW`. `libcapture.so` oraz `libdatastore_shared_counter.so` nie deklarują `DT_SONAME` w żadnym ABI. To uwaga do metadanych buildu, nie dowód podatności.

## Pokrycie po trzech partiach

| Kategoria | Oczekiwane | Otrzymane | Wynik |
|---|---:|---:|---|
| Języki | 25 | 25 | 100% |
| Gęstości DPI | 7 | 7 | 100% |
| ABI | 4 | 4 | 100% |
| Splity konfiguracyjne | — | 36 unikalnych | 36/36 |

Pełne SHA-256, rozmiary i klasyfikacja: [indeks 36 splitów](../../apkm/all-splits-index.json). Metadane wydania: [info.json](../../apkm/source-metadata-2632129.json).

## Granice audytu

- ZIP CRC, ścieżki, manifesty, identyfikatory split, rozmiary, hash i obecność bloku podpisu sprawdzono statycznie.
- Nie wykonano `apksigner` dla APK. Późniejszy audyt folderu META-INF osobno zweryfikował podpis CMS/PKCS#7 pliku `APKMIRRO.SF` przy użyciu osadzonego certyfikatu APKMirror; nie jest to weryfikacja zaufania certyfikatu ani oficjalnego podpisu OpenAI.
- Nie wykonano instalacji ani testu emulatorowego: brak `base.apk`.
- Splity konfiguracji nie zawierają DEX z logiką aplikacji. Nie można z nich raportować ekranu, uprawnień, endpointów ani kodu aplikacji.
- Wszystkie oryginalne binaria pozostają byte-for-byte niezmienione. Chat+ otrzymuje własne źródła i własną identyfikację.
