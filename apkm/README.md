# Android APK intake

Place original APKs here in their received form. Keep each delivery batch separate in its audit records (initial-batch-001.json, batch-002.json, and so on). Never overwrite an earlier batch's manifest.

For each file, retain its original filename and SHA-256. The audit tool reports ZIP integrity, binary manifest identity, split name, min SDK, signing-block structure, 32-byte stamp-cert-sha256 value, native ABI path/class/machine compatibility, and dangerous ZIP paths or size conditions.

The audit is static. A signing block's presence and a matching certificate-stamp value are not a substitute for cryptographic signature verification. When Android SDK Build Tools are available, also run:

    apksigner verify --verbose --print-certs path/to/file.apk

Do not patch resources or native libraries in-place. Make source-level changes in the owning project, then rebuild and sign the whole compatible release set.
