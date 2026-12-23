# Chat+ Android shell — validation record

## Verified repository state

- Commit branch: `main`
- Independent Android application ID: `io.github.mojealterego.chatplus`
- Locale resource bundles: 13
- String resources per locale: 25
- Android XML resources: 19
- SVG brand master: 1

All 13 committed locale XML files were fetched from the current GitHub `main` branch and checked individually: each has 25 string keys, contains `workspace_control_label`, no longer contains the obsolete `privacy_label` key, and has the session-accurate offline draft text.

## Executed local checks

| Check | Result | Scope |
|---|---:|---|
| Python regression tests | 14/14 PASS | Resource split classification/audit and Android string-contract tests |
| Localization contract | PASS | 13 bundles, 25 keys per bundle, no missing/extra/duplicate keys or label mismatch |
| XML well-formedness | 19/19 PASS | Android app resource XML |
| SVG well-formedness | PASS | Chat+ brand master |
| Kotlin compiler | PASS | Pure Kotlin domain reducer compiled with local kotlinc |
| Kotlin reducer smoke assertions | 19/19 PASS | Empty submit, draft retention, provider state, stale response/failure, empty response, bounded error, success, disconnect, retry and clear |
| Android Gradle unit tests | NOT RUN | Gradle and Android SDK are unavailable in this environment |
| Android APK assembly | NOT RUN | Gradle and Android SDK are unavailable in this environment |
| Device/emulator UI test | NOT RUN | No assembled Chat+ APK or emulator available |

The 11 JUnit reducer tests are committed at `android/app/src/test/...`; they have not been executed because the Android Gradle toolchain is unavailable. The 19-assertion command-line Kotlin smoke harness exercises the pure domain reducer without Android dependencies.

## Toolchain baseline

The module is configured for Android Gradle Plugin 9.4.0, Gradle 9.6.0, compile/target API 37, Build Tools 36.0.0, JDK 17+, Compose compiler plugin 2.2.10, Compose BOM 2026.09.00 and Activity Compose 1.13.0.

Official release/configuration references:
- Android Gradle Plugin 9.4.0 release notes: https://developer.android.com/build/releases/agp-9-4-0-release-notes
- Compose BOM: https://developer.android.com/develop/ui/compose/bom
- Activity release versions: https://developer.android.com/jetpack/androidx/releases/activity

## Engineering boundary

The current UI is a real first-party shell, not a connected AI assistant. There is no model/provider adapter, persistent database, durable offline queue, retrieval pipeline, long-term memory or credential store yet. Sending without a provider produces an explicit error and retains the current draft. Draft state uses Compose saved-instance-state restoration; it is not a guarantee of persistence after force-stop, clearing app data or uninstall.

No comparative “1000× better” claim is made. That claim requires a controlled benchmark with a fixed baseline, identical tasks/devices/providers and measured task success, factuality, p50/p95/p99 latency, resource use and security/privacy outcomes.

## Third-party APK batch handling

The supplied `com.openai.chatgpt` split APKs remain byte-for-byte unchanged. Their static audit is separate from Chat+ source implementation. No `base.apk` was supplied, so the third-party release set cannot be assembled or installed from these batches.
