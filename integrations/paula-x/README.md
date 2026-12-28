# PAULA X — integration boundary and local hardening

## Source identity

- `PAULA.zip`: SHA-256 `75560283fe0366521eb3f0f63e7e6b64e3a183a7ea4118b2527d734951093503`.
- `PAULA_X_PRODUCTION_PACKAGE_v1.0.0.zip`: SHA-256 `c3ca2269222ea40f9f7d5bbf52a496c3476be22c12b9ead63b0a20c4b8f8b6d4`.
- Both source archives include an MIT license. Preserve its copyright notice when redistributing source.
- The production package's `MANIFEST_SHA256.txt` was verified: 487 payload entries, no missing, extra or mismatched payload files.
- PAULA source archive subtree: 388 files. Production root: 488 files. 387 common paths; 381 byte-identical; 6 content changes. One file exists only in the source subtree; 101 files exist only in the production package.
- **Provenance mismatch:** `source_provenance.json` inside the production package claims source archive SHA-256 `db2d2f1b17e8f2021ce86aca876fbf014a0485b924378021f76662bb311ab424`, which does not match the user's supplied `PAULA.zip` SHA above. Do not claim that the package is derived from that exact uploaded archive until the discrepancy is explained.

## Applied-review patch

`patches/v1.0.0/0001-assurance-sqlite-hardening.patch` is a review patch only; it has been applied to a temporary copy of the source archive, not to the original ZIP and not to the Android runtime.

It fixes:
1. Initialization cleanup masking the original exception if `sqlite3.connect()` fails before `self._db` exists.
2. SQLite database/WAL/SHM file permissions being broader than owner-only under a common POSIX umask.
3. Exported package version `4.3.0a1` disagreeing with `pyproject.toml` release metadata `4.9.0a1`.

The patch performs POSIX `lstat` regular-file checks and applies mode `0600` to the database and sidecars. Keep the journal inside a trusted, app-private directory. The patch does not prove that every ancestor directory is free of symlinks or hostile replacement races.

Patch SHA-256: `a76352536dd8f73aa6d4b1f2f3b1fd8266113b602a4d3babf8039d4ebaf1c95a`.

## Verification

Applied to a clean temporary extraction of the production package:

- `python -m compileall -q paula_x tests`: PASS.
- Selected test suites: 46/46 PASS (assurance protocol, gateway, fuzz, matrix, tools, hardening review, package manifest and release gate).
- The complete package test discovery was attempted but exceeded the 300-second execution window in `test_java_swift_v45.TestNewBackends.test_java_compilation_and_semantic_parity`. The complete suite is therefore **not certified**.
- The package reports 461 unit tests, 89/89 deterministic simulations and CTest 4/4 in its own evidence files; these are source-reported results, not a complete independent rerun in this environment.

## Open defects and boundaries

- `recover_pending()` attempts to decode a pending signed envelope using the current time. When the original 60-second envelope has expired, decoding rejects it and the journal record remains `pending`. Do not bypass TTL and execute stale work. Design an authenticated `Expired/DeadLetter` state with audited operator reconciliation before enabling automatic recovery.
- `AuthenticatedGateway` is explicitly single-process. The three virtual simulator nodes share one SQLite journal; this is not multi-host consensus or cluster-wide exactly-once execution.
- Handler purity is a caller contract, not a property enforced by Python.
- The audit HMAC chain detects modifications but does not detect deletion of a valid tail without an external anchor.
- No physical FPGA, GPU, Android device, or deployed multi-node cluster validation is included.
- Voice/audio/media rights must be checked separately before redistributing assets, even though the source code declares MIT.

## Integration decision

PAULA X remains an isolated optional subsystem. The Android app must call it only through explicit, authenticated domain ports. Do not execute arbitrary model-generated commands, scripts, shell tools, or external effects. Zenoh is not bundled by this patch.


## Second review patch — authenticated expiry and dead-letter state

`patches/v1.0.0/0002-authenticated-expired-envelope-deadletter.patch` follows patch 0001 and adds:
- a recovery-only decoder that verifies canonical structure, tenant, payload and HMAC before identifying an expired envelope;
- an immutable `expired` journal state with an HMAC audit event;
- rejection of journal expiry when the message ID or exact wire digest does not match;
- recovery behavior that never calls the handler for an expired envelope;
- tests proving forged expired envelopes are not dead-lettered and expired records cannot be committed.

Patch SHA-256: `fa5f378a5853f5be07f8e21e3ba3d23e253efd3c87804c9f7cefb4bacac24165`.

Both patches applied in order to a clean extraction of the original production ZIP. Combined selected suites: 50/50 PASS; compileall PASS. This remains a patch against an isolated source package, not an Android runtime integration.
