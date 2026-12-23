# APK split batch 001 — audit report

**Result:** 10/10 individual APK files pass the static structural audit. The split set as a whole is **INCOMPLETE** because no base APK was included.

## Package identity

| Field | Verified value |
|---|---|
| Package | com.openai.chatgpt |
| Version code | 2632129 |
| minSdkVersion | 32 |
| Certificate stamp | 3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d |
| APKs supplied | 10 |
| Individual files | 10 PASS, 0 WARN, 0 ERROR |
| Complete install set | No — base.apk missing |

All ten files contain the same 32-byte stamp-cert-sha256 value and an APK signing-block structure with matching leading/trailing size fields. This is a structural observation, not cryptographic verification of signatures.

## Per-file inventory

| File | Size (bytes) | Split identity | Native libraries | SHA-256 |
|---|---:|---|---:|---|
| split_config.tr.apk | 798930 | config.tr | 0 | 992366e047e138ffc39fac00baee4a661f57d12ff19dc919241032757e012905 |
| split_config.tvdpi.apk | 387409 | config.tvdpi | 0 | cc732907faef5b6baa7f46d2a43d3f80b6f0aa9674998b4228003a1cc29450d6 |
| split_config.uk.apk | 1061074 | config.uk | 0 | e34f1569301caaf1050ffc945bd7f10666a0a5032bbcf57136522d70ca871bf8 |
| split_config.vi.apk | 884946 | config.vi | 0 | 725adb2b0d669f692dfb8a2cd5eae33cb39efbe4189a8fd887d038dad13d611c |
| split_config.x86.apk | 21169137 | config.x86 | 11 | 8c99e2791b859150481191aeda04c1cb9c17d760192e285c0e79033aa04c17ac |
| split_config.x86_64.apk | 20091922 | config.x86_64 | 11 | bf673b29268336025561d7da861d5848563447754cdcadc1c51427df51e9dba9 |
| split_config.xhdpi.apk | 395068 | config.xhdpi | 0 | e2f7fa5a50a9737dcdebbe87f93a1136e5a922db872611491e78a46ca2f16fec |
| split_config.xxhdpi.apk | 456633 | config.xxhdpi | 0 | 07eaa61176ef3271ca84ab4de360e3a9aa9ed0a7ee491823b6e444ef99add1d0 |
| split_config.xxxhdpi.apk | 952352 | config.xxxhdpi | 0 | 7c860c9fb39a250c3f8ec92ed9502c7f4d930b59d520269868d2b6dd0401c969 |
| split_config.zh.apk | 1749202 | config.zh | 0 | bd27af4ba7296cc98176f6945b528f0d50d7fd0b6619bf44b8fede16614ac665 |

## Native ABI verification

Both native APKs contain 11 shared-library files. The ELF class and machine identifiers match their directory ABI:

- x86: ELF32, machine 3.
- x86_64: ELF64, machine 62.

The library filename sets are identical across the two ABIs:

- libandroidx.graphics.path.so
- libcapture.so
- libdatastore_shared_counter.so
- libimage_processing_util_jni.so
- liblkjingle_peerconnection_so.so
- libopenai_xplat_export.so
- libpl_droidsonroids_gif.so
- librenderscript-toolkit.so
- libsentry-android.so
- libsentry.so
- libsurface_util_jni.so

## Split classification

- Locale/resource configuration: tr, uk, vi, zh.
- Screen-density resources: tvdpi, xhdpi, xxhdpi, xxxhdpi.
- Native ABI resources: x86, x86_64.

## Findings and limits

1. No base.apk was supplied. The ten configuration splits are not a complete installable set.
2. No application source, Gradle project, or authorized signing configuration was supplied.
3. APK files are compiled artifacts. Altering their contents changes the signed payload; recompressing or renaming them is not a functional improvement.
4. The Android SDK Build Tools apksigner executable was not available in the analysis environment, so full cryptographic signature verification and device installation tests were not performed.
5. Native ELF headers and ZIP CRCs were checked. Dynamic execution, JNI behavior, performance, and runtime compatibility remain untested.

## Decision

Keep all received APK bytes immutable. Continue with the next batch without overwriting this report. Actual behavior/performance improvements require the corresponding source project or a permitted build pipeline, followed by rebuild, cryptographic signature verification, installation, and runtime tests.

Audit implementation: tools/apkm_audit.py. Regression tests: tests/test_apkm_audit.py.
