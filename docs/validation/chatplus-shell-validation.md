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
| GGUF download policy smoke test | 38/38 PASS | HTTP Range, storage, exact content identity and safe cache reuse |
| Android Gradle/JUnit tests | NOT RUN | Gradle and Android SDK are unavailable in this environment |
| Android APK assembly | NOT RUN | Gradle and Android SDK are unavailable in this environment |
| Device/emulator download test | NOT RUN | No assembled APK or emulator available |

The new JUnit tests are committed but have not been executed through Gradle. Six focused Kotlin smoke programs were compiled and run locally with kotlinc: download policy (38/38), verified model finalizer (5/5), revision-isolated partial files (15/15), request validation (14/14) and model storage safety (11/11), file integrity (5/5). These checks do not prove that the Android application module compiles.

## Android toolchain

The module is configured for Android Gradle Plugin 9.4.0, Gradle 9.6.0, compile/target API 37, JDK 17+, Compose compiler plugin 2.2.10, Compose BOM 2026.09.00, Activity Compose 1.13.0, WorkManager 2.11.0, OkHttp 4.12.0 and Lifecycle Runtime Compose 2.9.4.

This environment has Java and Kotlin compiler but no Android SDK or Gradle installation. APK assembly, Android JUnit execution, emulator tests and real Hub download tests remain unverified.

## GGUF implementation boundary

The current code discovers and downloads GGUF files, persists runtime settings and lists installed files. It does not execute inference. llama.cpp/llama.rn native integration, ABI packaging, JNI lifecycle, tokenizer/chat-template handling and inference benchmarks remain future implementation work.

Hub LFS SHA-256 is checked when available. Without a Hub SHA-256, installation still requires an expected model size or a positive Content-Length on a full HTTP 200 response; an unbounded stream without any completion boundary is rejected. Size or HTTP length checks are not equivalent to cryptographic content authentication.

No model weights are committed to Git. The `.gguf` and partial-download extensions are ignored by Git.


## Incremental verification — 2026-12-25

- APK stamp-sidecar validation: **10/10** focused Python tests passed against 20 binary sidecar fixtures. The 10 current uploaded files were also read directly and hashed; their Git blob SHA-1 matches the committed raw 32-byte payload.
- GGUF download policy and installed-content reuse: Kotlin smoke source compiled with `kotlinc` and executed successfully — **38/38 assertions PASS**. A size-only installed-model cache hit is now rejected.
- Model file finalizer: Kotlin smoke test compiled and executed — **5/5 assertions PASS**; verified replacement preserves the previous destination on failed installation.
- Android Gradle/JUnit and APK assembly remain unverified in this environment because the Android SDK and Gradle are unavailable. These focused checks are not a substitute for full Android module build or WorkManager instrumentation tests.

- GGUF download request policy: Kotlin smoke test compiled and executed — **14/14 assertions PASS**; rejects mutable refs, path traversal/encoding ambiguity, invalid size, control characters and malformed digest metadata.

- WorkManager revision-to-UI status uses the supported WorkInfo.tags API; WorkInfo.inputData is not accessed by the Compose screen. The revision tag is derived only from a full commit SHA. The policy smoke test now includes deterministic tag generation and rejects mutable revisions.

- Hugging Face model metadata is rejected before listing files unless the resolved revision is a full 40–64 character hexadecimal commit SHA.

- Model storage safety: Kotlin smoke test compiled and executed — **11/11 assertions PASS**; direct-child directory policy, traversal, intermediate/final symlink rejection, unchanged symlink targets and symlink-safe installed-model enumeration.

- Model file integrity: Kotlin smoke test compiled and executed — **5/5 assertions PASS**; known SHA-256, symlink target preservation and rejection of directory inputs.

- Incremental download chunk policy: included in GGUF download policy smoke suite — **38/38 assertions PASS**; rejects disk-space shortage, declared-size overflow and `Long` counter overflow, including unknown total size.

- The final completion-boundary guard also rejects a zero-length HTTP 200 response as proof of model completion. The GGUF policy smoke suite now includes this case (**38/38 assertions PASS**).

- The committed sidecar index regression module adds four repository-level checks: exact 20-file inventory, corrupted payload rejection, unexpected sidecar rejection and symlink rejection. A 20-file staging mirror generated from the verified common blob passed the same four conditions; the checkout-bound unittest itself remains pending a local repository test run.


## Provider adapter test status

- Added `HuggingFaceApiTest.kt` with ten deterministic OkHttp-interceptor tests. All responses are synthesized locally; no test contacts Hugging Face.
- Covered: successful two-page pagination, quoted commas in Link headers, foreign-origin pagination, page cycles, malformed immutable revisions, oversized and truncated JSON, safe handling of 401/403/404/429, redirect refusal and conflicting duplicate file metadata.
- These JUnit tests are committed but **NOT RUN** through Gradle. They are not included in the smoke PASS counts. The new `org.json` test dependency supplies a real JSON implementation for JVM tests rather than Android's mocked platform stub.

## Aktualny stan weryfikacji po hardeningu — 2026-12-25

| Zakres | Wynik |
|---|---:|
| GGUF download policy (Range, granice rozmiaru, chunk guard i cache SHA-256) | 38/38 PASS |
| Bezpieczna podmiana istniejącego modelu | 5/5 PASS |
| Pliki częściowe: symlinki, katalogi, offset, rewizje i sprzątanie | 17/17 PASS |
| Walidacja żądania pobrania GGUF | 14/14 PASS |
| Model storage: containment i enumeracja bez podążania za symlinkami | 11/11 PASS |
| SHA-256 plików bez podążania za symlinkami | 5/5 PASS |

Testy `HuggingFaceApiTest.kt` (10 przypadków) są zapisane, ale **NOT RUN** — brak środowiska Gradle/Android SDK. Test `tests/test_apk_stamp_sidecar_index.py` również jest zapisany, ale test powiązany z rzeczywistym checkoutem nie został uruchomiony; sprawdzono jedynie staging fixture. Pełny Android Gradle/JUnit, APK assembly i WorkManager instrumentation pozostają **NOT RUN**.


## Przyjęcie trzeciej partii APK sidecarów — 2026-12-25

- Dodano 10 nazw: ja, iw, it, in, hu, hi, hdpi, fr, fi, et.
- Zweryfikowane bezpośrednio bajty: **10/10 plików po 32 bajty**, wspólny embedded digest i payload SHA-256; wszystkie wskazują ten sam Git blob co wcześniejsze 20.
- Łączny indeks po aktualizacji: **30/30** plików.
- Test regresyjny rozszerzono o ochronę katalogu przed symlinkiem, sprawdzanie typów całkowitych w JSON, brakujące pliki i duplikaty nazw bez rozróżniania wielkości liter.
- Test checkout-bound wymaga uruchomienia w lokalnym klonie; w tej sesji nie deklaruję jego wyniku jako PASS.
- Weryfikacja rzeczywistego podpisu APK i tożsamości signera pozostaje poza zakresem walidacji sidecarów.


## Trzecia partia — końcowa walidacja sidecarów

- Repozytorium main: 30 plików sidecar; 30/30 mają 32 bajty i jeden wspólny Git blob SHA-1.
- Indeks: 30 nazw, trzy partie po 10, distinct_payload_values = 1.
- Lokalne testy staging: **9/9 PASS**. Test checkout-bound nadal wymaga uruchomienia z pełnym lokalnym checkoutem.
- APKM manifest audit pozostaje bez zmian: **39/40** payloadów, brak base.apk. Sidecary nie są payloadami manifestu i nie potwierdzają podpisu APK.


## Przyjęcie czwartej partii APK sidecarów — 2026-12-26

- Dodano sześć brakujących nazw widocznych w strukturze APK: `ar`, `arm64_v8a`, `armeabi_v7a`, `de`, `en`, `es`.
- Każdy nowy plik: 32 bajty, zgodny bajtowo ze wspólnym payloadem sidecarów.
- Kanoniczny indeks i oczekiwana liczba testu zwiększone z 30 do 36.
- Indeks rozróżnia teraz splity językowe (25), gęstości ekranu (7) i ABI (4).
- Test checkout-bound nadal NOT RUN; nie przypisano mu wyniku PASS.


## Sidecar validator hardening — 2026-12-26

- Canonical sidecar index now lists 36 supplemental files, partitioned into 25 language, 7 density and 4 ABI qualifiers.
- Production validation is exposed by `python3 tools/apk_stamp_sidecars.py --index-dir apkm/stamp-sidecars --expected-count 36` and checks index schema, batch partition, dimension partition, duplicate JSON keys, type exactness, path safety and all binary payload hashes.
- Local staging mirror checks for the hardened implementation: 29/29 focused tests PASS; `compileall` PASS; CLI index check PASS. The actual checkout-bound test against GitHub `main` is committed but NOT RUN in this environment.
- APK signature verification and signer trust remain separate checks and are not inferred from sidecar equality.
