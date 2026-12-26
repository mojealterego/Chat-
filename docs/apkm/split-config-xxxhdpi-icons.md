# `split_config.xxxhdpi` — asset intake and vector ports

## Scope and source identity

The supplied screenshots identify the source directory as `split_config.xxxhdpi/res/drawable-xxxhdpi-v4`. The two companion binary files identify the split as `config.xxxhdpi` for package `com.openai.chatgpt`, version code `2632129` (minimum SDK 32).

| Input | Bytes | SHA-256 |
|---|---:|---|
| `AndroidManifest.xml` | 1,180 | `7a16064260489fef8bd92c2ee3da67839ca7629d30e8ee8c8406435e15ff73ba` |
| `resources.arsc` | 23,300 | `647e8b7abc443fecf142e990f2fc2ea42898a24d7f553ba408789c15e59a8c9d` |

The source binary files and six WebP assets are identified in the provenance manifest by exact byte lengths and SHA-256 digests. Raw third-party APK members are not copied into the Chat+ repository. The uploaded originals remain unchanged; derived vector assets are separate Chat+ resources.

## Resource-table cross-check

`resources.arsc` has a `RES_TABLE_TYPE` root (`0x0002`), exact declared length, one package chunk (`0x7f`, `com.openai.chatgpt`), a global string pool with 134 entries, a type pool with 20 entries and a key pool with 134 entries. The global pool lists 13 `widgets_icon_*` resources in `res/drawable-xxxhdpi-v4/`.

## Six supplied icons and new vector resources

| Source asset | Original | Dimensions | Logical size at xxxhdpi | Vector drawable | Mask delta* |
|---|---:|---:|---:|---|---:|
| `widgets_icon_question_mark.webp` | 1,158 B | 128×128 px | 32×32 dp | `widgets_icon_question_mark.xml` | 0.651% |
| `widgets_icon_section_button.webp` | 530 B | 64×64 px | 16×16 dp | `widgets_icon_section_button.xml` | 1.389% |
| `widgets_icon_tick.webp` | 368 B | 96×96 px | 24×24 dp | `widgets_icon_tick.xml` | 0.465% |
| `widgets_icon_title_dismiss.webp` | 970 B | 72×44 px | 18×11 dp | `widgets_icon_title_dismiss.xml` | 0.000% |
| `widgets_icon_tooltip_tail.webp` | 2,192 B | 80×80 px | 20×20 dp | `widgets_icon_tooltip_tail.xml` | 0.000% |
| `widgets_icon_validated.webp` | 888 B | 64×66 px | 16×16.5 dp | `widgets_icon_validated.xml` | 0.320% |

*Mask delta is the pixel difference between the source alpha mask thresholded at 128 and the simplified contour mask used to generate the vector path. The contour approximation tolerance is 0.45 source pixels. It measures geometric approximation, not Android rendering output.*

The six vector drawables are available from the Android `drawable` resource set and scale independently of the xxxhdpi raster resolution. Their canvas sizes preserve the source's logical dp dimensions. Compound `evenOdd` paths preserve counters/transparent cutouts (notably the question-mark glyph). Colors are sampled from the dominant fully opaque source pixels; UI code may apply a Compose tint where theme adaptation is desired.

## Remaining icons visible in the resource table

The table names 13 icons in this family. Seven additional files are referenced by the compiled table but were not included in this upload, so they have not been fabricated or marked complete:

- `res/drawable-xxxhdpi-v4/widgets_icon_clear.webp`
- `res/drawable-xxxhdpi-v4/widgets_icon_dismiss.webp`
- `res/drawable-xxxhdpi-v4/widgets_icon_ellipsis.webp`
- `res/drawable-xxxhdpi-v4/widgets_icon_error.webp`
- `res/drawable-xxxhdpi-v4/widgets_icon_index_recent.webp`
- `res/drawable-xxxhdpi-v4/widgets_icon_magnifying_glass.webp`
- `res/drawable-xxxhdpi-v4/widgets_icon_magnifying_glass_24.webp`

## Verification

- Binary manifest decoded and cross-checked against the resource-table package identity: **PASS**.
- Resource-table root, package header, package-relative string-pool offsets and child chunk bounds: **PASS**.
- Six source WebP RIFF/VP8X chunk bounds, dimensions, alpha flags, byte lengths and SHA-256 values: **PASS**.
- Six Android vector XML resources: XML parse, viewport, dp dimensions, path grammar, fill color and `evenOdd` fill checks: **PASS**.
- Repository unit tests (manifest identity, malformed XML, viewport and fill type mutation, missing resource and symlink rejection): **8/8 PASS**.
- Android Gradle/AAPT2 resource compilation and runtime rendering: **NOT RUN** (Android build toolchain unavailable in this execution).

## Audit commands

```bash
python -m unittest tests.test_vendor_icon_resources -v
python tools/vendor_icon_audit.py
```

## Scope boundary

The vector resources are added to Chat+ as reusable Android assets; they are not yet wired to a screen because the upload does not specify which Chat+ UI control should consume each icon. No behavior, theme, or third-party APK binary was modified.
