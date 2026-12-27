# Source asset provenance

The icon manifest records supplied source filenames, resource qualifiers, byte lengths, SHA-256 digests and pixel dimensions. Derived Chat+ resources are Android VectorDrawable XML files under `android/app/src/main/res/drawable*/`.

## Current catalog

- 13 widget icons
- 3 external integration/reaction icons
- 5 reaction icons
- 1 onboarding brand mark
- 50 subagent theme variants
- 4 general UI utility icons
- 2 health brand/integration icons
- 4 health zero-state illustrations
- 39 framework UI assets

Total: 121 vector resources.

Batch 015 adds one phone action resource in `drawable-xhdpi-v4` and one RTL spinner in `drawable-ldrtl-xxxhdpi-v17`. The latter has a different source digest from the existing non-RTL spinner and is kept as a separate resource. Its source is Nine-Patch, while the VectorDrawable does not preserve Nine-Patch stretch/padding metadata; layout validation is required before style wiring. Batch 016 adds Glance switch ON/OFF thumb states and a fingerprint dialog error vector in `drawable-anydpi-v24`. The switch states remain separate resources with their original 40×26 dp geometry. Original vendor framework files remain untouched.
