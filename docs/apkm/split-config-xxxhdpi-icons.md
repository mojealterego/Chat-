# `split_config.xxxhdpi` — Chat+ icon redesign status

## Scope

The source widget family is catalogued as 13 icons in `resources.arsc`. All 13 have individual Chat+ VectorDrawable resources. Additional assets are catalogued separately: three integration/reaction icons from batch 002, five reactions, one onboarding brand mark and 23 subagent variants across batches 003–005.

## Design policy

The redesign changes glyph silhouettes, geometry, layering and color treatment while preserving each icon's semantic purpose. Close and clear are deliberately distinct: `widgets_icon_dismiss` is a close X, while `widgets_icon_clear` is a circular clear/reset action. Search variants remain separately optimized. The health integration uses a generic heart-and-pulse tile, not an Apple logo. Theme and variant assets for Wisteria, Sunbeam, Sprout, Seafoam and Lilac Mist remain individually addressable. Light and dark assets are never collapsed into one resource.

## Inventory

| Group | Count | Resource directory |
|---|---:|---|
| Widget icons | 13 | `android/app/src/main/res/drawable/` |
| External icons | 3 | `android/app/src/main/res/drawable/` |
| Reaction icons | 5 | `android/app/src/main/res/drawable/` |
| Onboarding icons | 1 | `android/app/src/main/res/drawable/` |
| Subagent icons | 23 | `android/app/src/main/res/drawable/` |
| **Total** | **45** | Individual XML drawables |

See [batch 002](split-config-xxxhdpi-icons-batch-002.md), [batch 003](split-config-xxxhdpi-icons-batch-003.md), [batch 004](split-config-xxxhdpi-icons-batch-004.md), [batch 005](split-config-xxxhdpi-icons-batch-005.md) and [source metadata](../../apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json).

## Verification

The repository validator checks XML structure, declared dp size, source dimensions, source SHA-256 metadata, path command arity, fills/strokes, unique resource mapping, and symlink/path safety. Run:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Batch 005 source intake: 10/10 inspected, nine unique assets redesigned, one byte-identical duplicate detected and recorded. Unit tests, Python compilation, AAPT2/Gradle compilation and device rendering remain separate execution checks; do not infer their status from source registration alone.

## Source integrity

Original uploaded WebP files and vendor APK members remain unchanged. The repository records source digests and derives new Chat+ resources; it does not patch or re-sign the third-party split.
