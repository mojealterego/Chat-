# Chat+ Android application foundation

This is a first-party Android application module with the independent application ID `io.github.mojealterego.chatplus`.

## Current implementation

- Native Android application module with Jetpack Compose.
- Independent app label, vector mark and adaptive launcher icons.
- Dark Chat+ design tokens and theme.
- 13 string bundles: English plus ko, ms, nl, pl, pt, ru, sv, th, tr, uk, vi and zh.
- A pure Kotlin UI reducer for empty, ready, loading, success and error states.
- Late provider responses and failures are ignored when the UI is no longer loading.
- Restored `LOADING` state becomes a visible error instead of leaving an endless spinner after process recreation.
- The initial screen explicitly reports that no AI provider is configured; it does not invent model responses.
- No network permission, provider key or credential is included in this initial shell.

The current draft is held by Compose `rememberSaveable` and Android saved-instance-state restoration. It is not yet stored in a database. Do not promise retention after force-stop, app data clearing, uninstall, or a device restart without a persistence layer. Offline-first durable history is a future implementation task.

## Build baseline

- Android Gradle Plugin 9.4.0
- Gradle 9.6.0
- Android SDK compile/target API 37
- Java 17 or newer
- AGP built-in Kotlin (AGP 9.4 default KGP 2.2.10)
- Compose compiler Gradle plugin 2.2.10
- Compose BOM 2026.09.00
- Activity Compose 1.13.0

AGP 9.4 requires Gradle 9.6, SDK Build Tools 36.0.0 and JDK 17. This environment has Java and Kotlin compiler but no Android SDK or Gradle installation, so APK assembly/device testing has not been claimed.

To create the standard wrapper scripts/JAR in an Android SDK build environment:

```bash
gradle wrapper --gradle-version 9.6.0
./gradlew :android:app:testDebugUnitTest
./gradlew :android:app:assembleDebug
```

See the root README for Python audit, localization and Kotlin reducer checks.
