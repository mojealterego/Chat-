# Omega Gradle/Maven Platform

## Własne odpowiedniki

- Omega Gradle: deterministyczny orchestrator planu builda, offline mode, no-daemon i bezpieczne uruchamianie bez shell interpolation.
- Omega Maven: content-addressed resolver ogólnych artefaktów Maven.
- Omega Google Maven: adapter ograniczony do grup androidx/com.google.
- Omega Plugin Portal: adapter markerów pluginów Gradle, np. com.android.application:9.4.0.
- Omega Repository Chain: stały routing bez cichego fallbacku do innego typu repozytorium.

## Bramka

Każdy coordinate musi występować w lockfile. Artefakt bez zweryfikowanego
SHA-256 pozostaje UNRESOLVED i nie może zostać pobrany do zaufanego store.
Gradle jest opcjonalnym backendem wykonawczym; plan Omega działa i jest
testowalny bez Gradle/Android SDK.

## Dowód

```text
routing Maven/Google Maven/Plugin Portal: PASS
Omega Gradle offline plan: PASS
Omega tests: 13/13 PASS
pełna regresja: 304 testy PASS
```

Rzeczywiste checksumy, podpisy i wykonanie Android Gradle build pozostają
oddzielną bramką ścisłą, ponieważ środowisko nie ma Gradle/Android SDK.