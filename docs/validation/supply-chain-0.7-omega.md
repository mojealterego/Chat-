# Omega Supply-Chain — własne odpowiedniki 0.7

## Wdrożone komponenty

- tools/omega_supply_chain.py: kanoniczne coordinates, lockfile, content-addressed store, atomiczne zapisy, checksum SHA-256/SHA-512, resolver offline-first i kontrola HTTPS/redirectów.
- tools/omega_supply_chain.py: weryfikacja odłączonego podpisu przez openssl dgst -sha256 -verify; brak narzędzia lub niepoprawny podpis kończy się fail-closed.
- supply-chain/omega-lock.json: własny lockfile dla wejść Gradle, Google Maven, Maven Central i Plugin Portal. Wpisy bez dowodu mają status UNRESOLVED i nie mogą zostać pobrane do store jako zaufane.
- tools/omega_repro_build.py: deterministyczny fingerprint źródeł, lockfile, toolchainu i polityki reproducible build.
- supply-chain/reproducible-build.json: manifest 9 krytycznych wejść projektu.
- tools/supply_chain_gate.py: integracja manifestu Gradle, BOM-ów, lockfile Omega i checksum wrappera.

## Zasady bezpieczeństwa

- nie ma pobierania nieprzypiętego coordinate;
- nie ma akceptacji artefaktu bez dokładnego SHA-256;
- brak checksumu nie jest zastępowany nazwą, rozmiarem ani samym URL;
- UNRESOLVED pozostaje blokadą w resolverze;
- store jest adresowany hashem i nie nadpisuje poprawnego blobu;
- redirect poza pierwotny host jest odrzucany;
- reprodukowalność wykrywa dryf dowolnego wejścia i lockfile;
- podpis jest weryfikowany niezależnie od checksumu.

## Wynik testów

```text
Omega tests: 9/9 PASS
pełna regresja repozytorium: 300 testów PASS
normalna bramka supply-chain: PASS
strict checksum/signature gate: FAIL — 24 deklaracje bez rzeczywistych hashy
```

Ścisły FAIL jest prawidłowy: w środowisku nie wykonano jeszcze rzeczywistego pobrania artefaktów Gradle/Maven/Google Maven/Plugin Portal ani weryfikacji ich podpisów. Nie wpisano fikcyjnych checksumów.