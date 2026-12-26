# APK intake policy

Keep uploaded APK bytes immutable. The repository records hashes and structural analyses; compiled vendor APKs must not be renamed or patched to impersonate Chat+.

Every incoming part receives an immediate per-file audit:
- SHA-256 and exact file size;
- Android binary manifest, package, version and split identity;
- ZIP CRC, duplicate and unsafe archive paths, entry/expansion limits;
- resources.arsc presence and ZIP storage method;
- image decode and payload deduplication (read-only);
- native ABI classification and ELF review when present;
- signing-block structure and stamp fingerprint, explicitly not treated as cryptographic signature verification.

A collection of valid individual splits is not a valid release unless the matching base APK and required configurations are present. The strict release gate must fail closed on missing base APK, duplicate split identity, or mixed package/version/stamp.

Use `apksigner verify --verbose --print-certs file.apk` for cryptographic signature verification when Android Build Tools are available.

## Full APKM package audit

The current release intake includes the 36 split APKs, `info.json`, `icon.png`, `APKM_installer.url`, and the three META-INF signature files. Run the META-INF auditor with `--files-dir` to verify every payload digest. Do not edit or re-sign source APKs.

- [Full APKM package report](../docs/apkm/package-audit-2632129.md)
- [Machine-readable report and per-file hashes](package-audit-2632129.json)

Current result: 39/40 manifest payloads are present and match their SHA-1 digests; only `base.apk` is absent. The META-INF CMS signature is valid against the embedded APKMirror.com certificate, but certificate trust was not established. The APKs and META-INF are third-party signed artifacts and must remain immutable. The APKM `icon.png` is not Chat+ branding.

## Supplemental APK stamp-certificate sidecars

Thirty-six-six binary split sidecars are preserved unchanged under [stamp-sidecars/](stamp-sidecars/), with a machine-readable [inventory](stamp-sidecars/index.json) and a detailed [verification report](../docs/apkm/stamp-sidecar-audit.md). All 36 files contain the same 32-byte digest payload. This is a format and cross-split consistency result only; it is not APK signature verification and does not change the signed APKM manifest payload count above.
