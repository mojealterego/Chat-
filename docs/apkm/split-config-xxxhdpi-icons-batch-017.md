# Chat+ icon redesign — batch 017: call controls

## Source intake

Three resources from `res/drawable-anydpi-v21` were uploaded as `.xml`, but each is compiled Android Binary XML (AXML). The binary string pools and element attributes were decoded.

| Source | Bytes | SHA-256 | Vector viewport | Intrinsic size |
|---|---:|---|---:|---:|
| `ic_call_answer_video.xml` | 772 | `5d4cdaae5838ad9442c085f951b766b2808bff13b8c85a14e0bcf8571514492c` | 20×20 | 24×24 dp |
| `ic_call_answer.xml` | 1,356 | `5f6376dfe199d8a6e40033d3e623989d052c9b2f974d00c824fbb8b76fc6fde8` | 20×20 | 24×24 dp |
| `ic_call_decline.xml` | 1,528 | `2d825b79cce60203492ff09a04826db0ac8d9eb9bc0fb9fb139ae1aa5cde0f67` | 20×20 | 24×24 dp |

The original vectors declare `android:autoMirrored="true"` and tint resource ID `0x01010429`. Chat+ variants retain 24dp intrinsic dimensions, a 20×20 viewport and RTL auto-mirroring. They use fixed semantic brand colors instead of the original black tint.

## New Chat+ vectors

| Meaning | Resource | New visual treatment |
|---|---|---|
| Accept video call | `chatplus_framework_ic_call_answer_video.xml` | Teal camera body, mint confirmation mark and violet glint |
| Accept voice call | `chatplus_framework_ic_call_answer.xml` | Deep-teal handset, mint highlight and two call-signal arcs |
| Decline call | `chatplus_framework_ic_call_decline.xml` | Coral handset, dark-red contrast and white decline X badge |

All three are separate resources in `android/app/src/main/res/drawable-anydpi-v21/`. Vendor and AppCompat source files were not overwritten.

## Validation updates

- Framework UI assets: 39 → 42.
- Total vector catalog: 121 → 124.
- Auditor checks `android:autoMirrored` for entries whose manifest declares `auto_mirrored`.
- Tests cover source metadata, folder qualifier, dimensions, vector existence and a negative mutation that disables mirroring.

## Verification status

- AXML source identity, dimensions, viewport, tint reference and RTL mirroring decoded: **3/3**.
- New standalone VectorDrawable XML files authored: **3/3**.
- Manifest, auditor, regression tests and catalog docs updated.
- Full unit tests, Python compilation, AAPT2/Gradle and Android rendering: **NOT RUN** in this GitHub edit.

Run:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```
