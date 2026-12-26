# APK split stamp-certificate sidecars

This directory stores immutable 32-byte APK split stamp-certificate SHA-256 sidecars. The six upload batches currently represented in the repository are consolidated into one canonical inventory of 36 sidecars. Original payload bytes are preserved unchanged.

- Canonical index: [index.json](index.json)
- Full technical audit: [stamp-sidecar-audit.md](../../docs/apkm/stamp-sidecar-audit.md)
- Supported split dimensions: 25 language, 7 density and 4 ABI qualifiers.
- Validator: `python3 tools/apk_stamp_sidecars.py --index-dir apkm/stamp-sidecars --expected-count 36`

These are supplemental artifacts, not APKM manifest payloads. Matching values prove only byte-level sidecar consistency. They do not prove APK signature validity, signer identity, certificate trust or that the sidecars belong to a verified APK release.
