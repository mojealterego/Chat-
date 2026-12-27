# split_config — phone action and RTL spinner, batch 015

## Source inventory

Two individual drawable assets were supplied. The accompanying two JPEG-named screenshots are actually WebP-encoded folder screenshots; they were used only to establish the resource folders and were not catalogued as app assets.

| Source | Folder | Actual format | Bytes | Pixels | SHA-256 |
|---|---|---:|---:|---:|---|
| `common_full_open_on_phone.png` | `drawable-xhdpi-v4` | PNG, indexed palette with transparency | 489 | 128×128 | `e816dc0998f4ee90d7b630f17e16fcc2e72d91078c5315adaac4bc2da4c226d7` |
| `abc_spinner_mtrl_am_alpha.9.png` | `drawable-ldrtl-xxxhdpi-v17` | PNG, grayscale + alpha | 437 | 72×96 | `8c3de5389a4fedf23b1efdf1c7737ca7eb44f381c22369153dfa972613a4c448` |

The spinner source filename matches an earlier non-RTL entry, but the bytes differ (earlier source: 430 bytes; this source: 437 bytes). This is a separate density/layout-direction-qualified resource, not a duplicate.

## New Chat+ designs

| Meaning | New resource | Redesign |
|---|---|---|
| Open on phone | `chatplus_framework_open_on_phone.xml` | Dark device chassis, teal screen edge, layered outbound arrow and violet status glint |
| RTL spinner/dropdown marker | `chatplus_framework_spinner_rtl.xml` | Three-layer teal downward marker with a dark outline and violet accent |

The phone vector is stored in `drawable-xhdpi-v4`; the RTL spinner is stored in `drawable-ldrtl-xxxhdpi-v17`. The app's existing `chatplus_framework_spinner.xml` remains unchanged. The spinner source is named `.9.png`; its vector is a visual redesign only and does not preserve Nine-Patch stretch regions or content padding. The manifest blocks drop-in style wiring until layout behavior has been validated.

## Validator changes

The previous audit only accepted files directly under `res/drawable/`. This batch extends the path policy to allow a single XML file in a valid Android drawable qualifier directory, such as `drawable-xhdpi-v4` and `drawable-ldrtl-xxxhdpi-v17`. Nested paths, traversal segments, and non-XML extensions remain rejected.

The framework UI group is now 36 resources and the total catalog is 118 vectors.

## Verification

- Two source assets decoded and hashed: **2/2**.
- Two independent vector resources created: **2/2**.
- Source resource qualifiers retained: **2/2**.
- Nine-Patch source semantics explicitly recorded as not preserved for the RTL spinner: **1/1**.
- Existing non-RTL spinner retained without overwrite: **PASS by distinct manifest key and digest**.
- Auditor and tests updated for qualified drawable directories and new cumulative counts.
- Unit tests, Python compilation, AAPT2/Gradle and device rendering: **NOT RUN** in this GitHub-only edit.

Run:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```
