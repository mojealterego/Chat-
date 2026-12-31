# Roadmap 0.5 — local engineering evidence

Date: 2026-12-30. Baseline `main`: `eae722094e8a4785ebc21515cca4723b2f1a7974`. Python 3.12.16; Linux POSIX, OpenJDK 21. No GitHub Actions used.

## Recovered data and findings\n\nThe registry now separates structural completeness from recoverability. Missing original material is explicitly recorded as `IRRECOVERABLE` and is quarantined from import; this status never claims that the original bytes were recovered.

Both saved versions of chatplus-intake-48.json contained identical 578-line JSON arrays; the 48 distinct entries did not overlap the 60 canonical legacy archive receipts. All 48 corresponding original ZIPs (1,841,283,937 bytes) were materialized privately from the user's saved files, then each exact byte length and SHA-256 matched the receipt. No ZIP payload was extracted, executed, or uploaded. Member metadata only is committed.

- 108 archive receipts (107 well-formed SHA-256, one unresolved); 8 legacy duplicate submissions preserved.
- 48 member reports, 235,165 ZIP entries, 214,813 regular-file entries, 174,327 individually verified SHA-256, 40,538 rejected entries. 44 unverified Git commit hints read from exact ZIP comments.
- Brave Core: all 40,473 regular entries returned BadZipFile; independent opening of the first file reproduced “Bad magic number for file header”. Exact outer archive hash matches receipt; inner files are not verified. Other rejected entries include symlinks, expansion limits and casefold collisions. No rejected member is promoted.
- Batch 006 HTB-Certified-Penetration-Testing-Specialist-main.zip has an invalid historical SHA-256 string, repeated in the old assessment. No replacement digest is asserted without the original.
- 60 earlier ZIPs have archive-level receipts but the original bytes and member-level inventories were not available in the current repository or matching saved-file list. 91,093 regular files were previously reported for them, not independently rehashed. The strict gate deliberately remains failing.
- 43 APK provenance rows: 42 have reported or locally verified SHA-256; 3 META-INF control files locally verified; base.apk absent. 13 existing integration files fingerprinted.

## Acceptance matrix

| Criterion | Result | Evidence |
| --- | --- | --- |
| Canonical schema, deterministic index, archive deduplication/reference cross-check | PASS | registry consistency test and index |
| Revision pinning without inventing upstream commits | PASS for available evidence | digest identity, 44 ZIP-comment hints, unresolved receipts |
| Archive-level license evidence and explicit file-level unknowns | PARTIAL | archive declarations/assessments/candidates; no file-level rights certification |
| Per-member SHA-256, status and integration decision | PARTIAL | 48 reports; 60 missing, 40,538 rejected |
| Integration files and APK records | PARTIAL | 13 integration files; 43 APK records, one missing payload |
| Full local regression | FAIL (baseline failures remain; no new failing test) | below |
| Registry completeness | PASS | `build --check --require-complete` exit 0; all archive/APK records have explicit source disposition |\n| Full source verification | FAIL by design | `build --check --require-verified` exit 2; 60 archives and base.apk remain IRRECOVERABLE, one receipt UNVERIFIED |

## Actual test execution

- Baseline `bash tools/verify_chatplus.sh`: 267 Python tests; 227 passed, 6 failures, 34 errors.
- After changes: 281 tests; 260 passed, 6 failures, 15 errors. 19 previously failing/erroring tests fixed; 14 new tests pass, zero new failing test identities. Remaining prior failures cover APK parsing/metadata, installer execution mode and icon fixtures/contracts.
- Provenance-specific tests: 14/14 PASS. Existing external ZIP inventory tests: 18/18 PASS. Python compileall: PASS.
- `python tools/provenance_registry.py build --check`: PASS, deterministic checked-in index.
- `python tools/provenance_registry.py build --check --require-complete`: exit 0 (registry structurally complete)\n- `python tools/provenance_registry.py build --check --require-verified`: exit 2 (source verification remains blocked).
- Android strings: 13 bundles, 37 keys, PASS; brand validation 6/6 PASS, run separately because existing regression script stops at Python failure.
- Android Gradle/SDK and Kotlin compiler unavailable; native Android tests not run. No claim of 100% branch coverage.

The provenance scanner repairs missing pathlib imports, replaces quadratic path collision detection with a path index, rejects both colliding names, binds ZIP member reads to exact archive SHA-256 and normalizes unsafe directory errors. Unrelated failing test suites were not rewritten. Revert this commit to roll back. No 0.6 work was performed.
