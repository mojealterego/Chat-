# Batch 001 — per-file engineering disposition

This report is based on the ten uploaded APKs themselves. All files were audited individually with the repository's APK audit tool and the ZIP entries were also independently enumerated with Python's ZIP reader. The original APK bytes were not modified.

## Shared identity

| Property | Result |
|---|---|
| Package ID | `com.openai.chatgpt` |
| versionCode | `2632129` |
| minSdkVersion | `32` |
| Manifest `application.hasCode` | `false` on all 10 splits |
| Native ABI splits | `x86`, `x86_64` |
| Same 32-byte `stamp-cert-sha256` | Yes, all 10 |
| ZIP CRC | All 10 clean |
| Signing-block structure | Present and size fields consistent on all 10 |
| Cryptographic signing verification | Not performed; `apksigner` is unavailable in this environment |
| Whole install set | Incomplete: no `base.apk` |

**Identity warning:** these are compiled configuration splits of the package `com.openai.chatgpt`, not source files or a build of the new Chat+ repository. The uploaded set contains no Kotlin/Java/Dex application implementation.

## Individual file results

| File | Bytes | ZIP entries | Main payload | Deep result | Safe improvement disposition |
|---|---:|---:|---|---|---|
| `split_config.tr.apk` | 798,930 | 3 | 783,248-byte `resources.arsc` | Manifest, CRC, split identity and stamp pass | Locale resource split only. Translation quality/completeness needs the base resource table and source locale catalogue. Do not binary-patch a signed resource table. |
| `split_config.tvdpi.apk` | 387,409 | 262 | 251 raster assets: 73 PNG, 178 WebP; 9 XML; 33,520-byte resource table | CRC and image decoding pass | Includes 124 mdpi and 125 hdpi assets plus shared vector resources. Keep fallback density assets; removing them can change Android resource resolution. |
| `split_config.uk.apk` | 1,061,074 | 3 | 1,044,192-byte `resources.arsc` | Manifest, CRC, split identity and stamp pass | Locale resource split only. Needs base strings to test missing/extra translation keys. |
| `split_config.vi.apk` | 884,946 | 3 | 870,340-byte `resources.arsc` | Manifest, CRC, split identity and stamp pass | Locale resource split only. Needs base strings to test missing/extra translation keys. |
| `split_config.x86.apk` | 21,169,137 | 13 | 11 x86 ELF shared libraries | All 11 ELF32 / EM_386; all pass non-executable-stack, GNU_RELRO and BIND_NOW checks | Compiled native code; cannot safely optimize without native source, NDK build flags and ABI regression tests. |
| `split_config.x86_64.apk` | 20,091,922 | 13 | 11 x86_64 ELF shared libraries | All 11 ELF64 / EM_X86_64; all pass non-executable-stack, GNU_RELRO and BIND_NOW checks | Same source/build limitation as x86. Dependency lists match the x86 counterparts. |
| `split_config.xhdpi.apk` | 395,068 | 137 | 126 raster assets: 37 PNG, 89 WebP; 9 XML; 22,904-byte resource table | CRC and all raster decodes pass | 125 xhdpi assets plus the RTL spinner asset. WebP/PNG are already compressed formats and are stored as entries, which is appropriate for packaged raster resources. |
| `split_config.xxhdpi.apk` | 456,633 | 137 | 126 raster assets: 37 PNG, 89 WebP; 9 XML; 23,116-byte resource table | CRC and all raster decodes pass | Contains xxhdpi assets plus lower-density fallback resources and the RTL spinner. Do not remove fallback assets based only on filename. |
| `split_config.xxxhdpi.apk` | 952,352 | 137 | 126 raster assets: 37 PNG, 89 WebP; 9 XML; 23,300-byte resource table | CRC and all raster decodes pass | Contains xxxhdpi assets plus xxhdpi/xhdpi fallbacks. Largest assets are paired light/dark health illustrations at 1360×1472; optimization needs original art and visual quality thresholds. |
| `split_config.zh.apk` | 1,749,202 | 3 | 1,735,160-byte `resources.arsc` | Manifest, CRC, split identity and stamp pass | Locale resource split only. It is the largest locale table in this batch; size alone does not establish redundant strings or a defect. |

## Resource packaging observations

- Every included `resources.arsc` entry is stored (ZIP method 0), rather than compressed. This is intentional for Android resource-table access and is not an actionable compression defect.
- The four locale APKs contain only the binary manifest, resource table and certificate stamp. No DEX, native libraries or raster images are present.
- Density-specific APKs contain pre-compressed PNG/WebP assets. Re-encoding them without original sources, visual-diff thresholds and complete re-signing would be a destructive guess, not an engineering improvement.
- The tvdpi APK contains both mdpi and hdpi resource folders. Higher-density splits also retain selected lower-density fallback resources. Those are valid resource-resolution inputs and must not be deleted blindly.
- All raster images in density APKs were decoded successfully with Pillow; no corrupt PNG/WebP was found.

## Native libraries — shared result for x86 and x86_64

Both ABI splits contain the same 11 filenames, and matching libraries have the same `DT_NEEDED` dependency lists. Every one of the 22 ELF files has:

- `GNU_STACK` flags `RW` (non-executable stack).
- A `GNU_RELRO` program header.
- `BIND_NOW` / `NOW` binding flags, therefore full RELRO.
- No `.debug_info` / `.debug_line` sections in the inspected release payload.

20/22 libraries expose references consistent with stack-canary and FORTIFY instrumentation. The exception is `libcapture.so` on both ABIs; absence of these dynamic symbol references is a review item, not proof of a vulnerability. Source/build metadata is needed before making a security conclusion.

Two libraries (`libcapture.so` and `libdatastore_shared_counter.so`) do not expose a `DT_SONAME`. This is a low-priority build metadata review item, not an APK installation failure. `liblkjingle_peerconnection_so.so` carries SONAME `libjingle_peerconnection_so.so` on both ABIs; preserve this mapping unless the owning build definition proves it is accidental.

### Native payload size concentration

| Library | x86 bytes | x86_64 bytes |
|---|---:|---:|
| `libopenai_xplat_export.so` | 10,390,104 | 9,972,384 |
| `liblkjingle_peerconnection_so.so` | 7,077,996 | 6,466,208 |
| `libcapture.so` | 2,180,928 | 2,135,408 |
| `libsentry.so` | 923,984 | 868,520 |

The two largest libraries account for 83.05% of the x86 native payload and 82.35% of x86_64. They are the first profiling targets if source and benchmark workloads become available. Binary stripping/relinking without source would be unsafe; no debug sections were found to justify a simple strip pass.

## Tests executed for this batch

- Repository unit tests: **8/8 passed** using `python3 -m unittest discover -s tests -v`.
- APK audit command: **10 individual PASS, 0 WARN, 0 ERROR**.
- Independent ZIP CRC check: **10/10 clean**.
- Raster decode check: **all packaged PNG/WebP assets decoded**.
- ELF inspection: **22/22 correct ABI, non-executable stack and full RELRO**.
- x86/x86_64 shared-library filename and dynamic dependency parity: **11/11 pairs match**.

The test suite and APK auditor are not a substitute for install/runtime testing. No complete installation test is possible while `base.apk` is absent.

## What was and was not improved

**Improved in Chat+ now:** audit automation, reproducible per-file inventories, resource and native risk analysis, integrity checks, and regression tests.

**Not modified:** the ten original signed APKs. No resource, ELF, manifest, ZIP entry, signing block, or certificate bytes were patched. Changing any of those would invalidate the signed release set, and this batch does not include the base split or an authorized source/build/signing pipeline.

This batch is therefore **fully analyzed and individually validated**, but the original third-party APK payloads are **not claimed to be functionally enhanced**.
