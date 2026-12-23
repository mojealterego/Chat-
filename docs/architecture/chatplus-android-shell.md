# Chat+ Android shell — architecture and state contract

## Current implementation

The first-party Android module contains:
- presentation: a Compose home screen, brand theme and versioned saveable UI state;
- domain: pure Kotlin ChatUiState and ChatReducer;
- resources: 13 locale bundles, colors, theme, vector and adaptive launcher icons;
- tests: reducer transitions, stale-event handling and string-resource consistency.

No data, network or provider adapter is present yet. The initial send action deliberately enters ERROR when a provider is absent; the draft remains visible. This avoids an artificial response and gives the next engineering slice a clear integration seam.

The draft currently uses Compose `rememberSaveable` with Android saved-instance-state restoration. This protects the current screen state during supported activity/process recreation. It is not a Room/DataStore persistence guarantee and is not guaranteed after force-stop, clearing app data or uninstall.

## UI state machine

`EMPTY -> READY -> LOADING -> SUCCESS`

Failure transitions to ERROR while preserving the draft. Retry returns to READY only when a provider is connected. Disconnect moves any non-empty draft to ERROR. A response or failure is accepted only while LOADING; stale events are ignored. Empty responses become ERROR. A restored LOADING state becomes ERROR with its draft intact rather than showing an endless spinner. ClearConversation clears the transcript/draft but preserves provider connection state.

The reducer is a pure function. It performs no I/O, logging, storage or network calls and is directly unit-testable.

## Next implementation boundaries

1. Durable local storage: Room with schema migrations, transactional message writes, process-death recovery and offline queue.
2. Provider domain contract: request/response, cancellation, capability and retry semantics.
3. Provider adapters: authenticated HTTP clients, timeouts, retry budgets and secret storage.
4. Orchestration: cancellation, streaming, deduplication and idempotent request IDs.
5. Retrieval: provenance-bearing chunks, citation normalization and source visibility.
6. Memory: explicit user controls, retention limits, export and deletion.
7. Security: Android Keystore, encrypted credential persistence, redacted logs, TLS-only transport and least privilege.
8. Quality: unit/integration/UI tests, emulator matrix, Macrobenchmark and Baseline Profiles.

Do not mark any of those items implemented until the code and corresponding tests exist.
