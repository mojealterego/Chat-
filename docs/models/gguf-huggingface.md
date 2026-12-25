# Chat+ — GGUF model catalogue and Hugging Face downloads

## Implemented application flow

1. The user enters a Hugging Face model repository ID, for example `owner/model-GGUF`, and an optional branch/revision.
2. Chat+ resolves the revision to a commit SHA using the Hugging Face model API and rejects a missing, malformed or non-hexadecimal result before listing files. The downloader accepts only the resulting full immutable commit SHA, not a mutable branch name.
3. It reads the recursive repository tree and filters `.gguf` files. The file list exposes quantization, byte size and LFS SHA-256 when the Hub provides it.
4. The user selects a file. WorkManager queues one unique download job per repository/file.
5. The downloader requests the pinned commit path through the Hub `resolve` endpoint. It uses HTTP Range when a partial file exists, keeps the partial file after retryable network failures, and restarts if the server ignores the range. For `206 Partial Content`, it parses the complete `Content-Range` header and records both the declared response length and (when present) the total resource size.
6. On completion, it verifies the received body length against the declared range, the assembled file length against the resource total and Hub metadata, and LFS SHA-256 when available. It then replaces the installed model with the verified partial using a same-directory atomic move where supported; the previous destination is retained if validation or replacement fails.
7. Partial-file reads and writes use NIO with `NOFOLLOW_LINKS`; a resumed append is refused if the file is a symlink/non-regular file or its current length differs from the saved offset. Model storage and repository roots are validated as non-symlink direct-child directories, and every nested destination segment is checked before use. Partial filenames are derived from both the target file and pinned commit SHA, preventing bytes from one model revision from being appended to another.
8. Installed GGUF files are listed in the local model screen.

The application uses Hugging Face Hub APIs rather than scraping HTML. The Hub's recursive tree API exposes file sizes and LFS metadata; the resolved revision is pinned for the subsequent download.

## Runtime settings currently persisted

| Setting | Default | Accepted range / behavior |
|---|---:|---|
| Context size | 4096 tokens | 512–131072 |
| CPU threads | 1–8 based on device | 1–64 |
| GPU layers | 0 | 0–256 |
| Batch size | 512 | 16–4096 |
| Temperature | 0.7 | 0–2 |
| Top-p | 0.9 | 0–1 |
| Repeat penalty | 1.1 | 0.5–2 |
| mmap | enabled | Memory-mapped model loading |
| mlock | disabled | Requires mmap; may be unavailable or restricted on Android |

The UI also provides three validated quick profiles: Low memory (2048 context / 128 batch), Balanced (4096 / 256) and Long context (8192 / 512). Settings are validated and persisted in app-private preferences. They are configuration data only: they are not yet passed to an inference engine.

## Credentials and privacy

- Public repositories can be inspected and downloaded without a token.
- A Hugging Face read token is optional and is encrypted with an AES-GCM key held by Android Keystore.
- Tokens are not written to logs or WorkManager input data.
- The downloader uses HTTPS only.
- Private/gated repositories require the user to have access and to accept the model's terms on Hugging Face. Chat+ does not bypass access controls or licenses.
- Clearing the token removes its encrypted preference record. If the Keystore key becomes unavailable, the unreadable token is discarded.

## Storage and resilience

- GGUF weights are stored under Android app-specific external storage (`getExternalFilesDir("models")`) with an app-private internal-storage fallback, not in Git.
- Nested repository paths are preserved to prevent same-name file collisions.
- The downloader checks available disk space when the Hub reports the model size.
- Downloads are unique per repository/file, network-constrained and retried with exponential backoff. The stable destination key serializes revision changes so only one worker can replace a given installed filename at a time.
- The screen reads the pinned revision tag from WorkInfo.tags. A successful download for a previous revision is not shown as success for the currently selected revision and does not permanently disable its Download action.
- A revision-scoped `.part` file is retained for resumable retry; completed files are only exposed after size/hash validation. Stale partials are pruned only for the destination that has just been installed. A partial response with an unknown total is not finalized when Hub size metadata is also unavailable. A symlink, directory or other non-regular `.part` path is rejected before use for both resume and fresh writes.
- Model downloads can be several gigabytes. The user must check free device storage and thermal/battery constraints.

## Explicit non-goals / remaining work

- No GGUF binary is committed to this source repository. Model weights remain separately licensed assets downloaded by the user.
- The current screen does not load or execute a model. llama.cpp/llama.rn native runtime integration, ABI packaging, JNI lifecycle, context allocation and inference tests are separate work.
- The current settings profile is global, not per-model. Per-model overrides and settings export/import remain future work.
- Model deletion, storage quota policy, pause/resume controls and a full model details view remain future work.
- A download without a Hub-provided SHA-256 can only be checked against its expected byte size or (when Hub size is absent) a positive Content-Length from a full HTTP 200 response. A partial HTTP 206 response without a known total is never installed. These checks are not cryptographic content authentication. Such a previously installed file is not reused as a cache hit based on size alone; the selected immutable revision is downloaded again.


## Hugging Face catalogue response hardening

The catalogue client rejects malformed or oversized JSON (4 MiB maximum), invalid UTF-8, mismatched Content-Length, invalid resolved commit SHA values, pagination cycles and conflicting duplicate GGUF metadata. Next-page links are resolved against the current tree page and constrained to the same HTTPS host and exact repository tree path. Automatic HTTP redirects are disabled for catalogue requests. The page and file limits are 100 and 20,000 respectively.

The repository contains deterministic OkHttp-interceptor tests for normal two-page results, quoted commas in Link headers, foreign-origin links, pagination cycles, invalid revisions, oversized/truncated JSON, common authorization/not-found/rate-limit responses, redirect refusal and conflicting duplicate metadata. These tests are committed but not counted as executed until the Android/JVM Gradle test task runs.
