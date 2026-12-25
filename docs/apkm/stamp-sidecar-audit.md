# APK stamp-certificate sidecars — inventory and verification

## Inventory

The repository preserves 20 split sidecar files under `apkm/stamp-sidecars/`. Each original file is exactly 32 bytes. The 10 files in the latest upload batch (2026-12-25) were checked directly; the preceding 10 files had already been independently read and recorded in the earlier intake report.

All 20 payloads are byte-identical:

- Embedded digest bytes (hex): `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`
- SHA-256 of the 32-byte sidecar payload: `1d9c2a02a93816ff5c7ae64f9aad02c23de49dc514620db1a7ad624d2a83679c`
- File count: **20/20**
- Byte length: **32/32**
- Distinct payload values: **1**

The machine-readable file list is [stamp-sidecars/index.json](../../apkm/stamp-sidecars/index.json).

## Preserved files

- `split_config.ko-stamp-cert-sha256`
- `split_config.ldpi-stamp-cert-sha256`
- `split_config.mdpi-stamp-cert-sha256`
- `split_config.ms-stamp-cert-sha256`
- `split_config.nl-stamp-cert-sha256`
- `split_config.pl-stamp-cert-sha256`
- `split_config.pt-stamp-cert-sha256`
- `split_config.ru-stamp-cert-sha256`
- `split_config.sv-stamp-cert-sha256`
- `split_config.th-stamp-cert-sha256`
- `split_config.tr-stamp-cert-sha256`
- `split_config.tvdpi-stamp-cert-sha256`
- `split_config.uk-stamp-cert-sha256`
- `split_config.vi-stamp-cert-sha256`
- `split_config.x86_64-stamp-cert-sha256`
- `split_config.x86-stamp-cert-sha256`
- `split_config.xhdpi-stamp-cert-sha256`
- `split_config.xxhdpi-stamp-cert-sha256`
- `split_config.xxxhdpi-stamp-cert-sha256`
- `split_config.zh-stamp-cert-sha256`

## Verification boundary

The validator checks filename shape, regular-file status, exact byte length, safe file opening, duplicate names, common embedded digest, and (when requested) expected digest and file count.

This result proves only sidecar format and cross-split consistency. It does **not** verify the APK signing block, CMS signature, APK signer certificate, signer identity, certificate trust, or correspondence between these sidecars and a cryptographically verified APK. Use Android Build Tools (for example, `apksigner verify --verbose --print-certs`) on the actual APK files for signature verification.

These sidecars are preserved as binary source artifacts. They are not members of the 40 payload entries described by the APKM manifest audit and do not change the 39/40 APKM payload result.


## Repository regression protection

The test suite includes `tests/test_apk_stamp_sidecar_index.py`. It checks the full indexed set in a repository checkout and rejects a missing, extra, malformed, tampered, or symlinked sidecar. The test is discovered by `python3 -m unittest discover -s tests -v`.
