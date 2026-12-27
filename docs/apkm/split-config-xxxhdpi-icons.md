# `split_config.xxxhdpi` — Chat+ icon redesign status

## Scope

The source widget family is catalogued as 13 icons in `resources.arsc`. All 13 have individual Chat+ VectorDrawable resources. Additional assets are catalogued separately: three external integration/reaction icons, five reactions, one onboarding brand mark and 33 subagent variants across batches 003–006.

## Design policy

The redesign changes glyph silhouettes, geometry, layering and color treatment while preserving each icon's semantic purpose. Close and clear are deliberately distinct. Search variants remain separately optimized. The health integration uses a generic heart-and-pulse tile, not an Apple logo. Theme and variant assets for Wisteria, Sunbeam, Sprout, Seafoam, Lilac Mist and Lagoon remain individually addressable. Light and dark assets are never collapsed into one resource.

## Inventory

| Group | Count | Resource directory |
|---|---:|---|
| Widget icons | 13 | `android/app/src/main/res/drawable/` |
| External icons | 3 | `android/app/src/main/res/drawable/` |
| Reaction icons | 5 | `android/app/src/main/res/drawable/` |
| Onboarding icons | 1 | `android/app/src/main/res/drawable/` |
| Subagent icons | 33 | `android/app/src/main/res/drawable/` |
| **Total** | **55** | Individual XML drawables |

See batch documents 002–006 and [source metadata](../../apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json).

## Verification

Run:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Batch 006 intake: 10/10 unique source assets inspected and redesigned. Unit tests, Python compilation, AAPT2/Gradle compilation and device rendering remain separate execution checks and are not claimed as passed.

## Source integrity

Original uploaded WebP files and vendor APK members remain unchanged. The repository records source digests and derives new Chat+ resources; it does not patch or re-sign the third-party split.
