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
