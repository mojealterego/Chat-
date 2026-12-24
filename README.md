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

The local-model manager can inspect GGUF files in Hugging Face repositories, resolve and pin a model revision, queue direct HTTPS downloads through WorkManager, resume partial files, verify expected size and optional LFS SHA-256, and store model weights in app-private storage. An optional Hugging Face read token is encrypted using Android Keystore. Local runtime settings are validated and persisted.

**Inference is not yet implemented.** The GGUF files can be discovered and downloaded, but llama.cpp/llama.rn native runtime integration is still required before Chat+ can execute a local model. See [GGUF and Hugging Face architecture](docs/models/gguf-huggingface.md).

## Engineering validation

- [Chat+ Android shell validation record](docs/validation/chatplus-shell-validation.md)

Run local checks:

```bash
bash tools/verify_chatplus.sh
python -m unittest discover -s tests -v
```

## APK intake and audit

The supplied APK splits belong to package `com.openai.chatgpt`. Their binaries are preserved byte-for-byte and are used only for static analysis. They are not Chat+ source code and are not rebranded by changing labels or signing metadata.

- [Part 001 report](docs/apkm/initial-batch-001-file-by-file.md)
- [Part 002 report](docs/apkm/initial-batch-002.md)
- [Part 003 per-file report](docs/apkm/initial-batch-003.md)
- [Part 003 validation evidence](docs/apkm/initial-batch-003-validation.md)
- [Combined split inventory](apkm/all-splits-index.json)
- [Original release metadata](apkm/source-metadata-2632129.json)
- [Combined analysis — parts 001–003](docs/apkm/all-batches-001-003.md)

The three supplied batches now contain 36 unique configuration splits (25 locale, 7 density and 4 ABI). All 36 pass individual structural checks, but the release set remains **INCOMPLETE** because `base.apk` is missing. No installation or emulator verification is claimed.

Chat+ has its own C+ circuit identity. The supplied OpenAI icon remains a reference and is not used as the Chat+ launcher mark.

## META-INF signature evidence

Original APKMirror META-INF files are preserved byte-for-byte as Base64 snapshots under [apkm/meta-inf](apkm/meta-inf/). Their detached PKCS#7 signature and 40 manifest-section digests were verified locally. The signer certificate identifies APKMirror.com, not OpenAI; certificate trust was not established. The manifest declares `base.apk`, but its binary was not included with the META-INF upload, so the release set remains **INCOMPLETE**. See [the META-INF audit](docs/apkm/meta-inf-audit.md).
