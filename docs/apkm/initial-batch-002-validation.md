# Partia 002 — dowody weryfikacji

## Wykonane kontrole

| Kontrola | Wynik |
|---|---:|
| Testy parsera splitów i klasyfikacji | 7/7 |
| Testy walidatora lokalizacji | 7/7 |
| Razem testy jednostkowe | 14/14 PASS |
| Audyt pojedynczych APK | 10/10 PASS |
| CRC ZIP | 10/10 OK |
| Manifest / package / version / split identity | 10/10 zgodne |
| Stamp fingerprint | 10/10 zgodne |
| Blok podpisu APK | 10/10 strukturalnie obecny |
| Obrazy PNG/WebP | 288/288 zdekodowane |
| Walidacja zasobów Chat+ | 13 locale, 25 kluczy, 0 błędów |

## Wykonane polecenia

```bash
python3 -m unittest discover -s tests -v
python3 tools/apkm_resource_audit.py /path/to/split_config.*.apk --json report.json --markdown report.md
python3 tools/validate_android_strings.py android/app/src/main/res
```

Audyt CLI zwraca kod 3 dla całego zestawu bez base.apk. Jest to oczekiwany błąd bramki kompletności, mimo że każdy z 10 plików ma status PASS.

## Ograniczenia

- Nie wykonano kryptograficznej weryfikacji certyfikatu przez apksigner.
- Nie wykonano instalacji ani testu na emulatorze/urządzeniu.
- Nie oceniono kompletności tłumaczeń źródłowej aplikacji, ponieważ brak base.apk i źródłowego katalogu tekstów.
- Oryginalne APK nie zostały zmienione.
- Zasoby Chat+ przeszły walidację XML i zgodności kluczy; kompilacja Android/Gradle nie została jeszcze uruchomiona w tym środowisku bez Android SDK.
