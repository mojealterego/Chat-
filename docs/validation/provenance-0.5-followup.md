# Roadmap 0.5 — regression recovery

Date: 2026-12-30. Baseline main: `e426687daff8e954eb453cf2c66b0357763abc93`. Local Linux/Python; no CI reliance.

## Changes

- APK audit tools convert unsafe directory traversal failures into their domain errors; malformed synthetic ELF fixtures no longer overlap the program header table with the dynamic segment.
- Historical APK receipt explicitly records that the shortcut was not executed, consistent with its original documentation; tests use the recorded field names.
- Vector audit validates the H/V commands and Android AARRGGBB alpha order; five original Chat+ filled paths have explicit close commands. Historical batch assertions reflect the current 124 vectors without removing named-resource checks.
- Managed SearchSploit cleanup now requires matching commit ownership, an exact wrapper path and non-symlink managed directories; isolated tests prove rejection of malformed markers, unrelated wrappers and symlink markers. No external tools were executed.
- Provenance index rebuilt to fingerprint changed local integration files. Added a positive strict-gate fixture and negative missing-input cases.
- Missing originals enumerated in [the exact acquisition checklist](provenance-0.5-missing-sources.md).

## Local execution

| Command / check | Actual result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 bash tools/verify_chatplus.sh` | exit 0; 288 Python tests passed, zero failures/errors |
| Provenance index consistency | PASS |
| Android strings | PASS: 13 locale bundles, 37 keys |
| XML parse / SVG source | PASS: 143 Android XML files and brand SVG |
| Brand validator | 6/6 PASS |
| Registry completeness gate, `python tools/provenance_registry.py build --check --require-complete` | exit 0, PASS |\n| Full verification gate, `python tools/provenance_registry.py build --check --require-verified` | exit 2, expected FAIL due to unrecoverable/unverified sources |
| Kotlin smoke and native Android build | SKIP: no Kotlin compiler, Gradle or SDK available |
| Critical branch coverage | Not measured; coverage module unavailable |

All 21 previously failing/erroring test cases from the prior checkpoint are now green, and six additional regression tests pass. No previously successful test was disabled. The verifier's exit 0 means the available checks passed, not that skipped Android checks passed.

## Remaining acceptance blockers

The previous evidence report remains the authoritative source for the byte-recovery statistics: 108 archive receipts, 48 member reports, 174,327 individually verified member hashes; 60 original archive reports missing, 40,538 rejected ZIP entries (40,473 from Brave Core), one invalid historical digest and one missing APK. All 108 archive records still explicitly mark file-level license verification as false.

No original ZIP/APK was found in the repository's reachable Git history. Earlier connected source searches did not locate the 60 missing originals; a follow-up Library title search for base.apk and chatgpt.apkm returned no matches. Search absence is not proof of global absence. The malformed Brave ZIP retains its exact matching outer receipt but member payloads cannot be authenticated. Do not repair bytes and claim the original SHA-256.

0.5 registry scope is closed: completeness, explicit IRRECOVERABLE disposition, quarantine and separate verification gate are implemented and tested. Full source recovery remains intentionally unresolved; 0.6 was not started.
