# Game Builder — szkielet aplikacji Android (punkt 2 MVP)

Jeden modul `app`, Kotlin + Jetpack Compose. Ekran Game Buildera:
lista projektow i podglad JSON IR przykladowego projektu
(`app/src/main/assets/mala-gra-2d.json` = `../examples/mala-gra-2d.json`).

## Wersje (rozstrzygniete czystym buildem lokalnym)

Ten sam zestaw, ktory budowal Gra-dla-par 1-158: AGP 8.7.3,
Kotlin 2.0.21, Compose BOM 2024.12.01, activity-compose 1.10.0,
compileSdk/targetSdk 35, minSdk 26, Gradle 8.9, JDK 17.
Wersje z dokumentow projektowych (AGP 9.x, SDK 36/37, Filament)
wchodza dopiero po czystym buildzie i testach 16 KB — nie z papieru.

## 16 KB page size od startu

- Tylko ABI 64-bit (`arm64-v8a`, `x86_64`), `useLegacyPackaging=false`.
- `ci/check_16kb.py` sprawdza wyrownanie segmentow PT_LOAD >= 16384 B
  kazdej biblioteki .so w APK/AAB (wymog Google Play od 1.02.2027).
- `.github/workflows/gamebuilder-android.yml` — build + bramka 16 KB;
  workflow celowo tylko reczny (`workflow_dispatch`), Actions na
  koncie sa zablokowane billingowo.

## Build

```bash
cd gamebuilder/android
./gradlew :app:assembleDebug
python3 ci/check_16kb.py app/build/outputs/apk/debug/app-debug.apk
```

Nastepne punkty planu: lokalny LLM GGUF, GDD/schematy, pętla Godot,
eksport .oxg (docs/GAME-BUILDER-SCALENIE.md).

Uwaga: gradle-wrapper.jar to plik binarny i nie idzie przez push tekstowy;
przy pierwszym buildzie z sieci wrapper pobierze Gradle 8.9 wg
`gradle/wrapper/gradle-wrapper.properties` (albo uzyj lokalnego Gradle 8.9).
