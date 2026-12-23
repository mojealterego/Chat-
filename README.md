# Chat+

Chat+ is an independent AI workspace. The repository is being built as a first-party product, not as a re-label of another vendor's signed APKs.

## Product direction

- Independent Android application ID: `io.github.mojealterego.chatplus`.
- Provider-agnostic architecture; each AI provider must be an explicit adapter.
- User-controlled context, history and memory.
- Source transparency and clear separation between model output, retrieved evidence and local data.
- Offline-safe draft handling, conflict-aware persistence and explicit error/retry states.
- Measured quality goals: task success, factuality, p50/p95/p99 latency, token and network use, memory, battery and frame time.

"1000× better" is an engineering ambition, not a measured claim. It will be tested against a repeatable baseline before any comparative claim is made.

## Android application

The first-party Android module is under `android/app`. It includes an independent application ID, Jetpack Compose shell, reducer-driven UI states, Chat+ theme, vector/adaptive icons and 13 complete string bundles.

The initial UI explicitly reports when no AI provider is connected and never fabricates model responses. Drafts currently use Compose saved state for supported activity/process recreation; durable database history, network provider adapters, retrieval and long-term memory are not implemented yet.

## Engineering validation

- [Chat+ Android shell validation record](docs/validation/chatplus-shell-validation.md)

## APK intake and audit

The supplied APK splits belong to package `com.openai.chatgpt`. Their binaries are preserved byte-for-byte and are used only for static analysis. They are not Chat+ source code and are not rebranded by changing labels or signing metadata.

- [Part 001 report](docs/apkm/initial-batch-001-file-by-file.md)
- [Part 002 report](docs/apkm/initial-batch-002.md)
- [Combined split inventory](apkm/all-splits-index.json)
- [Combined analysis](docs/apkm/all-batches-001-002.md)
- [Part 002 validation evidence](docs/apkm/initial-batch-002-validation.md)

### Tools

- `tools/apkm_audit.py`: manifest, ZIP, ABI and signing-block structure.
- `tools/apkm_resource_audit.py`: locale/density/ABI classification, resource and raster inspection.
- `tools/apkm_release_gate.py`: fail-closed release-set completeness checks.
- `tools/validate_android_strings.py`: Chat+ localization key, label and placeholder validation.
- `tools/verify_chatplus.sh`: combined Python, XML/SVG and Kotlin state checks; runs Gradle build only when SDK and Gradle are available.

Run all local quality checks:

```bash
bash tools/verify_chatplus.sh
```

Run Python tests alone:

```bash
python -m unittest discover -s tests -v
```

Run the APK resource audit:

```bash
python tools/apkm_resource_audit.py path/to/split_config.*.apk --json report.json --markdown report.md
```

## Current limits

The received third-party split batches do not include `base.apk`; no original installation set can be assembled from them. They also do not include source code or a signing configuration. Chat+ is built independently and must receive its own source, provider integrations, persistent storage, security controls, tests and signing pipeline.
