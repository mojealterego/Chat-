# Chat+

Chat+ is the target repository for the application work. The initial repository was empty when work began, so the first increment establishes a repeatable intake and quality gate for Android split APK batches.

## Initial APK batch

The first received batch contains 10 configuration splits for package `com.openai.chatgpt`, version code `2632129`, with `minSdkVersion 32`.

All 10 individual files pass the static ZIP, binary-manifest, signing-block-structure, certificate-stamp consistency, and (where present) ELF architecture checks. The group is incomplete because no `base.apk` was supplied, so this set cannot be assembled or installation-tested independently.

The uploaded APK bytes have been preserved unchanged. These are compiled delivery artifacts, not editable application source code. Patching or repacking them without rebuilding and re-signing a complete compatible set would invalidate their integrity.

See the [per-file engineering report](docs/apkm/initial-batch-001-file-by-file.md), [batch summary](docs/apkm/initial-batch-001.md), and [native ABI comparison](docs/apkm/native-abi-compare-001.md).

## Repository layout

```text
apkm/
  README.md
  initial-batch-001.json

docs/apkm/
  initial-batch-001.md
  initial-batch-001-file-by-file.md
  native-abi-compare-001.md

tools/
  apkm_audit.py
  apkm_release_gate.py

tests/
  test_apkm_audit.py
  test_apkm_release_gate.py
```

## Audit and release-gate commands

Python 3.11+.

Run a static audit and emit both reports:

```bash
python tools/apkm_audit.py path/to/split_config.*.apk \
  --json apkm/batch-002.json \
  --markdown docs/apkm/batch-002.md
```

Run the strict release gate. Unlike the informational audit, this exits non-zero when the complete split set is missing its base APK or contains mismatched identities:

```bash
python tools/apkm_release_gate.py path/to/split_config.*.apk \
  --json apkm/batch-002.json \
  --markdown docs/apkm/batch-002.md
```

Exit codes: `0` = complete clean batch, `1` = warnings/review, `2` = invalid APK file(s), `3` = incomplete or inconsistent batch.

Run regression tests:

```bash
python -m unittest discover -s tests -v
```

## Engineering policy

1. Preserve every received binary byte-for-byte until its provenance, purpose, and replacement source are understood.
2. Do not mark an APK as improved merely because it was renamed, recompressed, or repacked.
3. For actual application changes, obtain the corresponding source project or an authorized build pipeline, then build, sign, install, and test the complete APK set.
4. Keep each incoming batch auditable: SHA-256, package identity, version code, split identity, min SDK, architecture, native libraries, and certificate-stamp consistency.
5. Never mix package IDs, version codes, or signing identities inside one install set.
6. Treat `base.apk` and its matching configuration splits as one versioned release unit.

## Current limitation

The present input does not contain `base.apk`, source code, Gradle files, or a signing configuration. This increment improves the intake, safety, and validation pipeline; it does not change application behavior.
