# Omega Toolchain

## Zakres

Repozytorium posiada własny, deterministyczny bootstrapper dla:

- Gradle 9.6.0;
- Eclipse Temurin JDK 21.0.13+2;
- Android SDK Platform 37.0 revision 2;
- Android Build Tools 37.0.0;
- Android command-line tools 17.0.

Lockfile: `toolchain/omega-toolchain.lock.json`.

## Właściwości

`tools/omega_toolchain.py`:

- wymaga HTTPS i przypiętych hostów redirectu;
- sprawdza rozmiar, SHA-256 oraz oficjalny SHA-1 Google SDK;
- używa content-addressed cache;
- instaluje atomowo i nie nadpisuje poprawnej instalacji;
- odrzuca traversal, symlinki i urządzenia w archiwach;
- nie używa przypadkowego systemowego Gradle/JDK;
- ustawia `JAVA_HOME`, `ANDROID_HOME` i `ANDROID_SDK_ROOT` dla Gradle;
- `gradlew` oraz `gradlew.bat` delegują do Omega Toolchain.

## Polecenia

```text
python3 tools/omega_toolchain.py validate
python3 tools/omega_toolchain.py plan
python3 tools/omega_toolchain.py bootstrap
./gradlew --version
```

Cache domyślnie znajduje się w `.omega/toolchains`; można go przenieść przez
`OMEGA_TOOLCHAIN_HOME`. `bootstrap` pobiera archiwa dopiero na żądanie i po
udanej walidacji zapisuje je pod SHA-256.

## Status dowodu

Lockfile i checksumy zostały sprawdzone lokalnie. Plan/validate są testami
deterministycznymi. Fizyczne uruchomienie `gradlew assemble` wymaga pobrania
JDK, Gradle i SDK oraz pozostaje osobną bramką HIL; bootstrapper nie oznacza
tego jako PASS bez faktycznego wykonania.

Wykonany dowód lokalny:

```text
bootstrap: PASS
Gradle 9.6.0: PASS
Temurin JDK 21.0.13+2: PASS
Android API 37 platform: PRESENT
Build Tools 37.0.0: PRESENT
Command-line Tools 17.0: PRESENT
```

Pierwszy HIL build dotarł do resolvera pluginów i został zatrzymany przez
`Network is unreachable` w JVM dla `dl.google.com`; własny shell bootstrap
pobrał i zweryfikował wszystkie archiwa. Jest to jawny `HIL_BLOCKED_NETWORK`,
nie PASS kompilacji.

## Omega Connected Network

`tools/omega_network.py mirror` pobiera artefakty przez host-side `curl`,
sprawdza lockfile Omega i tworzy `supply-chain/local-maven`. Build uruchamia
się jawnie przez:

```text
python3 tools/omega_network.py mirror
./gradlew --offline :android:app:testDebugUnitTest :android:app:assembleDebug
```

W tym trybie JVM nie łączy się z `dl.google.com`. Mirror zawiera indeks
`omega-mirror-index.json`, a brakujący artefakt kończy build błędem zamiast
cichego wyjścia do sieci.
