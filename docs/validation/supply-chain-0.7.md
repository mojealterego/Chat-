# Roadmap 0.7 — supply-chain gate

## Wdrożone

Dodano `tools/supply_chain_gate.py` oraz manifest
`supply-chain/dependencies.json`.

Brama sprawdza:

- dokładne wersje pluginów i zależności z wszystkich plików Gradle;
- brak dynamicznych wersji;
- zgodność manifestu z deklaracjami Gradle;
- HTTPS dla wrappera;
- oficjalny SHA-256 Gradle wrappera 9.6.0;
- obecność statusu weryfikacji przy każdej zależności;
- tryb fail-closed `--strict` dla brakujących checksumów i podpisów.

## Wynik

```text
python3 tools/supply_chain_gate.py
22 deklaracje, wrapper 9.6.0, status PASS

python3 tools/supply_chain_gate.py --strict
FAIL — 22 zależności bez zweryfikowanego checksum/signature

PYTHONDONTWRITEBYTECODE=1 bash tools/verify_chatplus.sh
294 testów — PASS, exit 0
```

## Stan punktu 0.7

Bramka i manifest są wdrożone. Pełny punkt pozostaje otwarty, ponieważ
środowisko nie ma Gradle/Android SDK i nie wykonano rzeczywistego rozwiązania
artefaktów Maven/Google Maven/Plugin Portal. Nie wpisano fikcyjnych hashy.
Następny podpunkt to pobranie zaufanego cache/repozytoriów, obliczenie
checksumów artefaktów, weryfikacja podpisów i test reproducible build.
