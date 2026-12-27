# Source asset provenance

The icon manifest records supplied source filenames, byte lengths, SHA-256 digests and pixel dimensions for the three icon batches. Derived Chat+ resources are separate Android VectorDrawable XML files in `android/app/src/main/res/drawable/`.

Current catalog:
- 13 widget icons
- 3 external integration/reaction icons
- 5 reaction icons
- 1 onboarding brand mark
- 4 subagent theme/variant icons

The original uploads remain immutable and are not repackaged into the repository. Never patch or re-sign the third-party APK split using these files as replacements.


Batch 005 adds nine unique redesigned subagent vectors. One repeated source (`codex_ui_subagent_sprout_wheel_dark.webp`) was identified by matching SHA-256 and recorded as a duplicate without creating another resource.


Batch 006 adds ten unique Lilac Mist and Lagoon subagent vector resources. See `docs/apkm/split-config-xxxhdpi-icons-batch-006.md`.
