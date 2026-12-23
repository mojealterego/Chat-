# Batch 001 — executed validation evidence

## Commands executed

```bash
python3 -m unittest discover -s tests -v
python3 tools/apkm_audit.py /mnt/data/split_config.*.apk \
  --json apkm/initial-batch-001-final.json \
  --markdown docs/apkm/initial-batch-001-final.md
python3 tools/apkm_release_gate.py /mnt/data/split_config.*.apk
```

## Results

| Check | Result |
|---|---|
| Unit tests | 13 passed, 0 failed |
| Per-file APK audit | 10 PASS, 0 WARN, 0 ERROR |
| ZIP CRC / structure | 10/10 clean |
| Binary Android manifest | 10/10 parsed |
| Package/version consistency | 10/10 identical |
| Certificate stamp | 10/10 same 32-byte value |
| Native ELF ABI | 22/22 match x86 / x86_64 |
| Native dependency parity | 11/11 paired libraries have matching DT_NEEDED lists |
| ELF non-executable stack | 22/22 |
| GNU_RELRO + BIND_NOW | 22/22 full RELRO |
| PNG/WebP resource decode | All packaged raster resources decoded |
| Whole split set | INCOMPLETE |

The strict release gate returned exit code **3**, by design: every individual APK is structurally valid, but the batch contains configuration splits only and has no `base.apk`. This is not a contradiction with the 10 PASS file result: file validity and release-set completeness are separate quality gates.

## Scope limits

- No Android SDK `apksigner` was available; cryptographic signature verification was not performed.
- No install or runtime test was possible without `base.apk`.
- No application source or authorized build/signing pipeline was supplied.
- Original APK bytes were kept unchanged.

## Reproduce

From repository root:

```bash
python -m unittest discover -s tests -v
python tools/apkm_audit.py path/to/*.apk --json report.json --markdown report.md
python tools/apkm_release_gate.py path/to/*.apk
```
