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

## 0.7b — materializacja rzeczywistych artefaktów

`tools/omega_materialize.py` rozróżnia rzeczywiste typy artefaktów: AndroidX
`.aar`, BOM-y `.pom`, markery pluginów `.pom` i biblioteki JVM `.jar`. Pobiera
wyłącznie dokładne wpisy lockfile, sprawdza HTTPS/redirect hosta, rozmiar,
SHA-256/SHA-512 i oficjalny sidecar SHA-256, a następnie zapisuje bajty pod
ich SHA-256 w lokalnym `supply-chain/store/`. Binarny store nie jest
źródłowo wersjonowany; repozytorium przechowuje lockfile i może odtworzyć
store przez materializer bez ryzyka obcięcia binariów w API Git.

Stan ostatniej materializacji:

```text
22 wpisy lockfile
22 artefakty pobrane, w tym 18 VERIFIED przez oficjalny SHA-256 sidecar
4 VIRTUAL (wersja dostarczana przez BOM)
6 UNRESOLVED (brak sidecara SHA-256 albo artefakt nie istnieje pod wersją)
18 plików w lokalnym content-addressed store
```

Raport maszynowy: `supply-chain/omega-materialization.json`.

`signature_status=NOT_REQUIRED` oznacza wyłącznie, że integralność została
potwierdzona oficjalnym SHA-256 sidecarem. Nie jest to twierdzenie o
weryfikacji podpisu OpenPGP. Markery pluginów, dla których portal publikuje
tylko SHA-1 bez przypiętego klucza publicznego, pozostają UNRESOLVED. Strict
gate pozostaje zamknięty do czasu uzyskania niezależnego dowodu dla wszystkich
pozostałych wpisów oraz ustalenia zaufanego łańcucha kluczy podpisu.

Wykonanie `assemble` przez prawdziwy Gradle/Android SDK jest osobną bramką;
repozytorium nadal nie zawiera `gradlew` ani Android SDK, więc plan Omega jest
PASS, a wykonanie HIL/Gradle pozostaje NOT_RUN.
