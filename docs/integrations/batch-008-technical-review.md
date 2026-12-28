# Batch 008 — technical review and hardening results

Date: 28 December 2026  
Repository target: `mojealterego/Chat-`, branch `main`

## 1. Scope and archive identity

Ten upload positions were received. Nine accessible archives passed ZIP CRC; the speculative-decoding archive was not available at its supplied path. Six accessible uploads were exact duplicates of Batch 007 and were not re-indexed as new source archives.

Three new source archives:
- `PAULA.zip` — SHA-256 `75560283fe0366521eb3f0f63e7e6b64e3a183a7ea4118b2527d734951093503`; 401 regular files.
- `PAULA_X_PRODUCTION_PACKAGE_v1.0.0.zip` — SHA-256 `c3ca2269222ea40f9f7d5bbf52a496c3476be22c12b9ead63b0a20c4b8f8b6d4`; 488 regular files.
- `zenoh-main.zip` — SHA-256 `3d1b9e16d47b248b64e95ae621d5bf257477da89383ebf018b582f050191945b`; 799 regular files and two symlinks.

The archive manifest records the intake preflight. The ZIP payloads themselves are not stored as GitHub blobs.

## 2. PAULA source comparison and package integrity

Comparison of the source subtree `PAULA/PAULA_X_Mind_Engine/` with the production package root:
- source subtree: 388 files;
- production root: 488 files;
- common paths: 387;
- byte-identical common files: 381;
- six common files differ: README and five benchmark/staging reports;
- one file is source-only; 101 files are production-only, including Assurance module, tests, reports and binary/native artifacts.

The production package's `MANIFEST_SHA256.txt` was independently checked: 487 payload files, zero missing, zero extra, zero mismatches.

**Provenance failure:** the production package's `source_provenance.json` names source SHA-256 `db2d2f1b17e8f2021ce86aca876fbf014a0485b924378021f76662bb311ab424`, not the SHA-256 of the supplied `PAULA.zip`. The two packages share most files but exact source lineage remains unproven.

## 3. PAULA Assurance review

The Assurance package includes strict canonical JSON, HMAC-SHA256, tenant identity, bounded envelope payloads, TTL, a SQLite WAL journal, idempotency, audit-chain verification, circuit breaking and deterministic simulation. It documents single-process operation and explicitly does not claim distributed consensus.

### Defects found and repaired in a review patch

1. **Constructor exception masking:** if `sqlite3.connect()` fails before setting `self._db`, cleanup dereferences the missing attribute and masks the original exception.
2. **SQLite sidecar permissions:** under a common POSIX umask, the base database file was owner-only while `-wal` and `-shm` were readable by group/others.
3. **Package version mismatch:** `pyproject.toml` declares `4.9.0a1`, while the package's exported `__version__` reports `4.3.0a1`.

Patch: `integrations/paula-x/patches/v1.0.0/0001-assurance-sqlite-hardening.patch`  
Patch SHA-256: `806f188da67c87c979333bbcda308976638e02e10b5f6f9fa73b4f3665fcf2a5`.

The patch was applied only to a clean temporary extraction. It is not a modification of the immutable user ZIP or an import into the Chat+ runtime.

### Test evidence

- `python -m compileall -q paula_x tests`: PASS.
- Exact selected command:
  `python -m unittest -q tests.test_assurance_v1 tests.test_assurance_gateway_v1 tests.test_assurance_fuzz_v1 tests.test_assurance_matrix_v1 tests.test_assurance_tools_v1 tests.test_assurance_hardening_review_v1 tests.test_package_manifest_v1 tests.test_release_gate_v1`
- Result: 46 tests, 4.616 seconds, OK.
- Full package discovery did not finish in the execution window; it timed out in `test_java_swift_v45.TestNewBackends.test_java_compilation_and_semantic_parity`. No global full-suite PASS is claimed.
- Source reports saying 461 unit tests, 89/89 simulations and CTest 4/4 are retained as source-reported evidence, not independent full verification.

### Outstanding PAULA defects / constraints

- An expired signed envelope left in `pending` is rejected by normal `decode()` during `recover_pending()`; the durable row remains `pending`. Do not bypass TTL or execute stale work. Add authenticated `Expired/DeadLetter` state and audited reconciliation before enabling automatic recovery.
- SQLite parent-directory path must remain trusted and app-private; this patch only hardens leaf database and WAL/SHM entries.
- HMAC audit chain has no external tail anchor; valid log-tail truncation is not detectable from local chain alone.
- Exactly-once is limited to deterministic side-effect-free handlers within one process.
- No hardware, FPGA, physical Android, production GPU or real multi-host deployment was tested.
- MIT code license does not automatically settle rights to every bundled voice/audio/model/media asset; retain separate asset rights review.

## 4. Zenoh review and Android port

Zenoh archive declares dual license EPL-2.0 OR Apache-2.0. Two symlinks were not followed during extraction.

Key compatibility finding: Chat+ currently has Android minSdk 26; the official Zenoh Kotlin Android binding documents minSdk 30. The dependency is not compatible with the current app baseline without an explicit product decision. No dependency was added.

Key upstream lifecycle finding: latest GitHub release information inspected on 28 December 2026 reports zenoh-kotlin 1.10.2. Issue #2675 describes close delays/timeouts with pending connect tasks and packet loss; Android reports describe old listeners/session links surviving a timeout. PR #2897 merged upstream main on 29 October 2026 and adds abortable pending-connect tasks plus an enabled regression test. The latest released 1.10.2 did not yet include that merge according to the maintainers' November comment. This is a release gate for reconnecting mobile sessions.

The source `DEFAULT_CONFIG.json5` is a schema example, not a secure deployment profile: it has broad peer discovery/autoconnect examples, permissive defaults, no default mTLS/ACL enforcement and a large receive-message limit. Do not copy it into Chat+.

### Chat+ changes

Added a transport-neutral Kotlin domain contract:
- defensive immutable payload copy;
- message/tenant identity validation;
- exact bounded topic paths (wildcards denied);
- 64 KiB payload ceiling and 60 s TTL ceiling;
- explicit retryability map;
- delivery receipt and duplicate semantics;
- explicit close result so a native session shutdown failure can be surfaced;
- deterministic fake covering offline, backpressure, duplicate, conflict and failed close.

Local verification with Kotlin compiler 1.9.0/JDK 21 and a local JUnit API shim: 8/8 contract tests passed. This is not a Gradle/JUnit Android build; Gradle wrapper/tooling is not available in the inspection environment.

## 5. Changes and acceptance status

- [x] Batch 008 archive intake and duplicate classification.
- [x] PAULA file-level identity comparison and production manifest SHA verification.
- [x] Selected Assurance source review and local hardening patch.
- [x] Selected Assurance regression suites: 46/46 PASS.
- [x] Transport-neutral Kotlin port plus deterministic fake tests: 8/8 passed with kotlinc harness.
- [x] Zenoh Android SDK compatibility and upstream lifecycle issue review.
- [ ] Full PAULA package test suite.
- [ ] Authenticated expired-message dead-letter lifecycle.
- [ ] Zenoh real SDK adapter and Android instrumentation.
- [ ] Physical Android soak, network transition, reconnect and bounded shutdown tests.
- [ ] Source/asset provenance and voice/media rights reconciliation.
- [ ] Full per-file review of all 1,688 new unique source files.
- [ ] Product integration only after user confirms all source batches have been supplied.

## 6. Security posture

Nothing in this review executes shell commands from PAULA, remote tools, model-generated code or Zenoh configuration. No credentials were committed. The Kotlin module is a domain port and a test fake, not a network client. The PAULA patch is preserved as a reproducible text patch, not represented as a production deployment.


## Follow-up patch 0002 — expired envelope recovery

A second review patch was produced and applied after 0001 to a fresh copy of the original production ZIP. It adds a recovery-only HMAC-authenticating decode path, a journal `expired` state, a signed audit event, strict wire digest/message ID matching, and gateway recovery that dead-letters expired envelopes without executing their handler.

Patch path: `integrations/paula-x/patches/v1.0.0/0002-authenticated-expired-envelope-deadletter.patch`  
Patch SHA-256: `097d6b23b710448c292073b6f9fc9e918900ae6edae68a860c596c80d2f40de6`.

The patch includes regression tests for successful dead-lettering, no handler execution, journal audit verification, rejection of mismatched wire bytes, and refusal to dead-letter a forged HMAC. Combined selected suites after 0001 + 0002: **50 tests, 5.276 seconds, OK**. `compileall`: PASS.

This resolves the identified expiry/recovery bug in the patched temporary source package. It does not claim that the original ZIP or a deployed PAULA runtime has been modified.
