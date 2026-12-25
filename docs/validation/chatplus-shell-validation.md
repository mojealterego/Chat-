# Chat+ Android shell — validation record

## Verified repository state

- Branch: `main`
- Independent Android application ID: `io.github.mojealterego.chatplus`
- Local model manager: Hugging Face GGUF discovery and WorkManager download pipeline committed.
- Locale resource bundles: 13
- String resources per locale: 37
- GGUF domain unit-test files: metadata, runtime settings and download policy.

All 13 locale bundles were fetched from the current GitHub `main` branch. Each contains 37 unique keys; the 13 key sets are identical and all contain the new model-manager resources.

## Executed checks

| Check | Result | Scope |
|---|---:|---|
| Python regression tests | 14/14 PASS (prior shell baseline) | APK split audits and localization contract |
| Locale key parity | 13/13 PASS | 37 unique string keys per bundle |
| Chat reducer smoke test | 19 assertions PASS (prior shell baseline) | Chat UI state transitions |
| GGUF model/settings smoke test | 15 assertions PASS | Repository ID validation, GGUF paths, quantization, SHA metadata, size formatting and settings validation |
| GGUF download policy smoke test | 15 assertions PASS | HTTP Range resume/restart/reject, storage calculation and expected size |
| Android Gradle/JUnit tests | NOT RUN | Gradle and Android SDK are unavailable in this environment |
| Android APK assembly | NOT RUN | Gradle and Android SDK are unavailable in this environment |
| Device/emulator download test | NOT RUN | No assembled APK or emulator available |

The new JUnit tests are committed but have not been executed through Gradle. The 15-assertion GGUF domain smoke test and 15-assertion download-policy smoke test were compiled and executed locally with kotlinc. These checks do not prove that the Android application module compiles.

## Android toolchain

The module is configured for Android Gradle Plugin 9.4.0, Gradle 9.6.0, compile/target API 37, JDK 17+, Compose compiler plugin 2.2.10, Compose BOM 2026.09.00, Activity Compose 1.13.0, WorkManager 2.11.0, OkHttp 4.12.0 and Lifecycle Runtime Compose 2.9.4.

This environment has Java and Kotlin compiler but no Android SDK or Gradle installation. APK assembly, Android JUnit execution, emulator tests and real Hub download tests remain unverified.

## GGUF implementation boundary

The current code discovers and downloads GGUF files, persists runtime settings and lists installed files. It does not execute inference. llama.cpp/llama.rn native integration, ABI packaging, JNI lifecycle, tokenizer/chat-template handling and inference benchmarks remain future implementation work.

Hub LFS SHA-256 is checked when available. If a repository file has no Hub SHA-256 metadata, the downloader verifies the reported size only; this is not equivalent to cryptographic content authentication.

No model weights are committed to Git. The `.gguf` and partial-download extensions are ignored by Git.


## Incremental verification — 2026-12-25

- APK stamp-sidecar validation: **10/10** focused Python tests passed against 20 binary sidecar fixtures. The 10 current uploaded files were also read directly and hashed; their Git blob SHA-1 matches the committed raw 32-byte payload.
- GGUF download policy: Kotlin smoke source compiled with `kotlinc` and executed successfully — **14/14 assertions PASS**.
- Model file finalizer: Kotlin smoke test compiled and executed — **5/5 assertions PASS**; verified replacement preserves the previous destination on failed installation.
- Model partial-file handling: Kotlin smoke test compiled and executed — **9/9 assertions PASS**; verified no-follow file operations, symlink rejection for read/append/truncate, exact resume offsets and safe fresh writes.
- Android Gradle/JUnit and APK assembly remain unverified in this environment because the Android SDK and Gradle are unavailable. These focused checks are not a substitute for full Android module build or WorkManager instrumentation tests.

- GGUF download request policy: Kotlin smoke test compiled and executed — **10/10 assertions PASS**; rejects mutable refs, path traversal/encoding ambiguity, invalid size and malformed digest metadata.
