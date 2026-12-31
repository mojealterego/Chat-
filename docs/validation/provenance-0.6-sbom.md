# Roadmap 0.6 — SBOM i NOTICE

## Zakres

Dodano deterministyczny generator i walidator `tools/sbom_notice.py`.
Źródłem prawdy jest `docs/przypinanie-wersji.json`; wynik SBOM znajduje się
w `sbom/chatplus-sbom.cdx.json` i jest zapisany w formacie CycloneDX 1.5.

## Kontrole

- 37/37 przypiętych komponentów jest obecnych w SBOM.
- Każdy komponent ma nazwę, przypięty commit, licencję SPDX, moduł, falę,
  status przypięcia i atrybucję.
- Licencje obsługiwane przez bramkę: MIT, Apache-2.0, Unlicense oraz
  jawne wyrażenie MIT OR Apache-2.0.
- Brak licencji, brak wersji, brak atrybucji, duplikat komponentu lub dryf
  SBOM powoduje FAIL.
- `NOTICE` jest porównywany bajtowo z wyjściem generatora istniejącego
  rejestru pinów.
- Komponenty są oznaczone `PINNED_NOT_IMPORTED`; samo przypięcie nie jest
  dowodem, że kod został włączony do APK.

## Dowód

```text
python3 tools/sbom_notice.py --check
components=37, format=CycloneDX 1.5, status=PASS

python3 -m unittest -v tests.test_sbom_notice chatcore/tests/test_pinning.py
10/10 PASS

PYTHONDONTWRITEBYTECODE=1 bash tools/verify_chatplus.sh
exit 0
```

Kotlin/Gradle/Android SDK nie były dostępne w środowisku wykonawczym;
weryfikacja natywnego APK pozostaje osobną bramką HIL.
