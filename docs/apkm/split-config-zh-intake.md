# split_config.zh — binary intake and audit record

## Scope

This record covers the two original uploaded members supplied for the `split_config.zh` configuration APK:

- `AndroidManifest.xml`
- `resources.arsc`

These are compiled Android package artifacts, not editable application source. The original bytes must remain immutable. Any intentional binary change requires rebuilding the complete compatible APK set and signing it with the authorized signing identity; changing either member in isolation is not an acceptable hardening operation.

## Input evidence

| Member | Bytes | SHA-256 | Structural observations |
|---|---:|---|---|
| `AndroidManifest.xml` | 1,144 | `c3de4bec2de4c8c1e7dd9b808412d10eff1d2069b60fdc9af65f86c2dfa54a37` | Android binary XML; root chunk type 0x0003; header size 8; declared size equals actual size |
| `resources.arsc` | 1,735,160 | `5da51df1a79a24ee1f8a77ba629e32b3e385fbeb394ca4c475f1fb8e8bc03c47` | Resource table type 0x0002; header size 12; declared size equals actual size; one package chunk |

## Manifest observations

The binary XML string pool contains:

- package: `com.openai.chatgpt`
- split: `config.zh`
- Android namespace: `http://schemas.android.com/apk/res/android`
- manifest, application and uses-sdk element names
- attributes including `versionCode`, `minSdkVersion`, `hasCode`, `extractNativeLibs` and `splitTypes`

The manifest is a configuration split manifest, not the base application manifest. A complete semantic audit must decode typed attribute values and cross-check package/version/minSdk/split identity against the master APK inventory and base APK. The base APK is still absent from the supplied release set.

## Resource-table observations

The resource table has exactly one top-level package chunk:

- package ID: `0x7f`
- package name: `com.openai.chatgpt`
- package chunk declared size: 782,340 bytes
- top-level string-pool chunk declared size: 952,808 bytes
- top-level chunks end exactly at byte 1,735,160

The table's top-level chunk boundaries are contiguous and terminate at the exact file length. This is a structural check only; it is not equivalent to a full AAPT2 resource-table semantic validation.

## Security and correctness boundaries

- Preserve both source files byte-for-byte; do not patch compiled resources in isolation.
- Verify ZIP CRC, member sizes, compression bounds, path safety and duplicate members at the containing APK level.
- Decode all resource-table child chunks, package/type/key string pools, type-spec/type entries, sparse and offset16 entry maps, complex bags, configuration qualifiers and string references before asserting semantic validity.
- Verify that locale resources are actually tagged for the expected Chinese locale(s); the split name alone does not prove the internal resource configuration set.
- Cross-check all referenced resource IDs and package IDs; detect duplicate resource IDs, invalid offsets, malformed UTF-8/UTF-16, invalid value types and out-of-bounds entry data.
- Use Android SDK Build Tools (AAPT2 and apksigner) for independent semantic and cryptographic verification. Neither tool was available in the local execution environment during this intake.
- Do not claim signature validity from the certificate-stamp sidecar digest or APK signing-block size fields.

## Verification status

| Check | Result |
|---|---|
| Manifest exact declared length | PASS |
| Manifest binary XML root header | PASS |
| Manifest package and split strings | PASS |
| Resource-table exact declared length | PASS |
| Resource-table top-level chunk bounds | PASS |
| Single package chunk identity | PASS |
| Full AAPT2 resource-table semantic validation | NOT RUN — AAPT2 unavailable |
| Cryptographic APK signature verification | NOT RUN — apksigner unavailable |
| Full split installation / runtime test | BLOCKED — base.apk missing |

## Reproducibility

Input paths were the user-provided uploads `/mnt/data/AndroidManifest.xml` and `/mnt/data/resources.arsc`. SHA-256 values above identify the exact bytes inspected. This document records analysis; it does not replace the original APK members or assert that the binary resources have been modified.
