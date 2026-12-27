# `split_config.xxxhdpi` — Chat+ icon redesign status

## Scope

The source widget family is catalogued as 13 icons in `resources.arsc`. All 13 have individual Chat+ VectorDrawable resources. Additional assets are catalogued separately: three external integration/reaction icons, five reactions, one onboarding brand mark and 50 subagent variants across batches 003–008.

## Design policy

The redesign changes glyph silhouettes, geometry, layering and color treatment while preserving each icon's semantic purpose. Close and clear are distinct. Theme and variant assets for Wisteria, Sunbeam, Sprout, Seafoam, Lilac Mist, Lagoon, Coral Pop and Clear Sky remain individually addressable. Light and dark assets are never collapsed into one resource.

## Inventory

| Group | Count |
|---|---:|
| Widget icons | 13 |
| External icons | 3 |
| Reaction icons | 5 |
| Onboarding icons | 1 |
| Subagent icons | 43 |
| General UI utility icons | 3 |
| **Total** | **75** |

See batch documents 002–008 and [source metadata](../../apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json).

## Verification

Run the unit tests, resource audit and Python compilation:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Batch 007 has ten unique uploaded sources and ten new vector files. Unit tests, Python compilation, AAPT2/Gradle compilation and device rendering have not been run as part of this remote edit.

## Source integrity

Original uploaded WebP files and vendor APK members remain unchanged. The repository records source digests and derives new Chat+ resources; it does not patch or re-sign the third-party split.
