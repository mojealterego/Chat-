# Chat+ Android application

Independent Android application ID: `io.github.mojealterego.chatplus`.

## Features in this source baseline

- Jetpack Compose application shell and Chat+ brand resources.
- Reducer-driven chat UI states: EMPTY, READY, LOADING, SUCCESS and ERROR.
- 13 localized resource bundles.
- Local GGUF model catalogue backed by the Hugging Face Hub API, with bounded JSON parsing, strict immutable revision validation and same-origin pagination.
- Direct GGUF downloads through HTTPS and WorkManager.
- Resumable HTTP Range downloads with strict byte-count checks, retry and destination-keyed unique-work serialization.
- Hugging Face catalogue requests reject automatic redirects, foreign pagination links, pagination loops and conflicting file metadata.
- Revision-isolated partial files, no-follow regular-file checks and hash-verified reuse of already installed models; size-only cache hits are not trusted.
- WorkManager revision tags let the UI distinguish a completed old revision from the currently selected revision without reading worker input data. Invalid Hub commit metadata is rejected before model listing.
- Expected file-size and optional Hub LFS SHA-256 verification before finalizing a model; when Hub size/hash is absent, a positive Content-Length on a full HTTP 200 response is required as a completion boundary.
- Encrypted optional Hugging Face read token using Android Keystore AES-GCM.
- Persisted local runtime settings: context size, CPU threads, GPU layers, batch size, temperature, top-p, repeat penalty, mmap and mlock.
- App-specific model storage (`getExternalFilesDir("models")`, with internal fallback); model binaries are not committed to Git.

## Launcher branding

The launcher uses `mipmap-anydpi-v26/ic_launcher.xml` and `ic_launcher_round.xml`. The foreground is the native VectorDrawable `res/drawable/ic_chatplus_mark.xml`; the icon background has a separate `chatplus_icon_background` token; Android 13 themed icons use `drawable/ic_chatplus_monochrome.xml`. The canonical vector source is `../branding/chatplus-mark.svg`. Run `python3 ../tools/validate_chatplus_brand.py` after changing any launcher or brand resource.

## Important implementation boundary

The GGUF screen currently discovers and downloads model files and stores runtime configuration. It does **not** load or execute GGUF models yet. The llama.cpp native runtime, JNI/NDK integration, device-specific acceleration, tokenizer/chat-template handling and inference tests are still required. Runtime settings are persisted but are not yet consumed by an inference backend.

Private or gated Hugging Face repositories require a user-provided read token and accepted model terms. Chat+ does not bypass repository access or model licenses.

See [GGUF and Hugging Face architecture](../docs/models/gguf-huggingface.md).

## Build baseline

- Android Gradle Plugin 9.4.0
- Gradle 9.6.0
- Android SDK compile/target API 37
- Java 17 or newer
- Compose compiler plugin 2.2.10
- Compose BOM 2026.09.00
- Activity Compose 1.13.0
- WorkManager 2.11.0
- OkHttp 4.12.0
- Lifecycle Runtime Compose 2.9.4

AGP 9.4 requires Gradle 9.6, SDK Build Tools 36.0.0 and JDK 17. This environment has Java and Kotlin compiler but no Android SDK or Gradle installation, so APK assembly/device testing has not been claimed.

To create the standard wrapper scripts/JAR in an Android SDK build environment:

```bash
gradle wrapper --gradle-version 9.6.0
./gradlew :android:app:testDebugUnitTest
./gradlew :android:app:assembleDebug
```

Run the repository's local checks with `bash tools/verify_chatplus.sh`.
