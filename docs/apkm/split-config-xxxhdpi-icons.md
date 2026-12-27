# `split_config.xxxhdpi` — Chat+ icon redesign status

## Scope

The source widget family is catalogued as 13 icons in `resources.arsc`. All 13 now have individual Chat+ VectorDrawable resources. Six icons from the previous intake have been redesigned rather than merely traced; seven additional widget assets are part of the latest ten-image batch. The remaining three images are integration/reaction graphics.

## Design policy

The redesign changes glyph silhouettes, geometry, layering and color treatment while preserving each icon's semantic purpose. Close and clear are deliberately distinct: `widgets_icon_dismiss` is a close X, while `widgets_icon_clear` is a circular clear/reset action. Search variants remain separately optimized. The health integration uses a generic heart-and-pulse tile, not an Apple logo.

## Inventory

| Group | Count | Resource directory |
|---|---:|---|
| Widget icons | 13 | `android/app/src/main/res/drawable/` |
| Integration/reaction icons | 3 | `android/app/src/main/res/drawable/` |
| Total redesigned vectors | 16 | Individual XML drawables |

See [batch 002 redesign details](split-config-xxxhdpi-icons-batch-002.md) and [source metadata](../../apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json).

## Verification

The repository validator checks XML structure, declared dp size, source dimensions, source SHA-256 metadata, path command arity, fills/strokes, unique resource mapping, and symlink/path safety. Run:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
```

AAPT2/Gradle compilation and device rendering are separate release checks and remain unrun here. The exact consuming Compose controls and resulting touch targets also require UI integration review.

## Source integrity

Original uploaded WebP files and vendor APK members remain unchanged. The repository records source digests and derives new Chat+ resources; it does not patch or re-sign the third-party split.
