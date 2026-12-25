# Chat+ Android shell — architecture and state contract

## Current implementation

The first-party Android module contains:
- presentation: Compose home screen, local model manager, brand theme and saveable UI state;
- domain: pure Kotlin chat reducer, GGUF metadata validation and runtime settings validation;
- data: Hugging Face Hub API client, Android Keystore token vault, WorkManager download worker and local settings store;
- resources: 13 locale bundles, colors, theme, vector and adaptive launcher icons;
- tests: chat reducer, GGUF metadata and runtime-settings tests.

## Chat state machine

`EMPTY -> READY -> LOADING -> SUCCESS`

Failure transitions to ERROR while preserving the draft. Retry returns to READY only when a provider is connected. Disconnect moves any non-empty draft to ERROR. A response or failure is accepted only while LOADING; stale events are ignored. Empty responses become ERROR. A restored LOADING state becomes ERROR with its draft intact rather than showing an endless spinner. ClearConversation clears the transcript/draft but preserves provider connection state.

The chat reducer is pure Kotlin and performs no I/O.

## GGUF data flow

`LocalModelsScreen -> HuggingFaceApi -> Hub model metadata + recursive tree -> GgufFile`

`ModelDownloadWorker -> HTTPS resolve/{commit}/{path} -> .part -> size/SHA-256 check -> app-private models directory`

- Repository IDs, immutable commit revisions, model paths, size metadata and optional SHA-256 metadata are validated before network or filesystem operations.
- A model revision is resolved to a commit SHA before file enumeration and download.
- Pagination links are accepted only from `https://huggingface.co`.
- Downloads use WorkManager with network constraints, unique work names and exponential retry.
- HTTP Range resumes a partial file. A `206` response is accepted only when its byte range is well-formed; the actual response byte count and declared resource total are checked before installation. If the server ignores Range, the partial is discarded and the download restarts.
- Partial files are inspected and written through NIO with `NOFOLLOW_LINKS`; every existing partial path must be a regular file, and resume is allowed only when the on-disk file size still matches the requested offset.
- The model storage root and repository directory must be non-symlink direct-child directories. Model destination resolution rejects symlinks in every existing path component and requires all resolved paths to remain under the selected repository directory.
- Installed model enumeration and cache hashing ignore symlinks; hashing uses a no-follow file channel. The shared ModelFileIntegrity utility is independently testable and is used by the Worker for installed files and verified partials.
- Each partial filename is derived from the exact destination and pinned commit SHA. Two revisions cannot append into the same `.part` file. The WorkManager unique-work key remains repository plus destination path, serializing replacement of the final installed filename.
- After a successful install, stale partials are pruned only for that destination; partials belonging to other model files in the same directory are retained.
- An installed model is reused only when a valid Hub SHA-256 is available and the actual installed bytes match it. Size alone cannot establish revision identity; without Hub SHA-256, Chat+ downloads the selected pinned revision rather than treating an equal-size file as a cache hit.
- Hugging Face resolved revisions are validated as full hexadecimal commit SHAs before model files are shown.
- The model screen compares the selected revision with the immutable revision tag attached to the WorkManager request and exposed through WorkInfo.tags; malformed metadata is displayed as an invalid state and disables download rather than throwing during composition. A completed download for an older revision no longer disables download of the newly selected revision.
- The final model is not renamed into its installed filename until an expected Hub size, Hub SHA-256 or positive full-response Content-Length establishes a trustworthy completion boundary and all available checks pass. An unbounded response without that boundary is rejected. Replacement uses a same-directory atomic move where supported and never deletes the previous destination before a verified partial exists.
- Optional Hugging Face read tokens are encrypted with Android Keystore AES-GCM.
- No credential is stored in WorkManager input data or application logs.

## Runtime settings

Context size, CPU threads, GPU layers, batch size, temperature, top-p, repeat penalty, mmap and mlock are validated and persisted in app-private preferences. mlock requires mmap. These settings are not yet wired to a model runtime.

## Explicit remaining boundaries

1. Integrate llama.cpp/llama.rn native inference for supported ABIs and device accelerators.
2. Pass the persisted settings into the native runtime and validate device memory before context allocation.
3. Add model deletion, quota management, pause/resume and model-specific profiles.
4. Add HTTP mock-server integration tests for Hub pagination, redirects, range resume, 401/403/404/429, interrupted streams and checksum mismatch.
5. Add WorkManager instrumentation tests, Compose UI tests, emulator/device matrix and long-download thermal/battery checks.
6. Add inference quality and performance benchmarks (tokens/s, first-token latency, p50/p95/p99, memory and thermal throttling).

Do not claim a model is running until the native runtime is integrated and inference tests pass.

- The Compose success refresh is emitted only when the completed WorkManager revision tag matches the currently selected model revision; completion of an older revision cannot refresh the selected model as if it had succeeded.


### Hugging Face API trust boundary

- Resolved model revisions are validated as full hexadecimal commit SHA values before tree enumeration.
- JSON response bodies are capped at 4 MiB, must be valid UTF-8 and must match a declared Content-Length when one is present.
- The API client disables automatic redirects. Pagination links must remain HTTPS on `huggingface.co`, retain the exact tree endpoint path and contain no user info or fragment.
- Pagination cycles and multiple next-page links are rejected. Relative pagination references are resolved against the current tree-page URL, not the host root. Tree traversal is limited to 100 pages and 20,000 GGUF files.
- Duplicate paths are accepted only when the complete parsed metadata agrees; conflicting metadata fails the listing.
- Local adapter tests use an OkHttp application interceptor and synthetic responses. They do not call the public Hugging Face service.
