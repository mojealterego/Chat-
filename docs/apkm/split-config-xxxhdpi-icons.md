# `split_config.xxxhdpi` — Chat+ icon and framework asset redesign

## Inventory

| Group | Count |
|---|---:|
| Widget icons | 13 |
| External icons | 3 |
| Reaction icons | 5 |
| Onboarding icons | 1 |
| Subagent theme variants | 50 |
| General UI utility icons | 4 |
| Health brand/integration icons | 2 |
| Health zero-state illustrations | 4 |
| Framework UI assets | 31 |
| **Total** | **113** |

Batches 002–013 contain source provenance and redesign notes. The catalog separates reusable icons, health illustrations and framework controls. Light/dark and pressed/idle states remain distinct.

## Batch 013

Nine framework UI resources were redesigned: scrubber thumb, popup surface, hard-key panel and five list-state variants. One alleged `.9.png` list-divider file was excluded because its payload is WEBP, not PNG, and has no valid Nine-Patch border metadata. Its evidence is recorded in the manifest.

Nine-Patch-derived replacements are separate vectors and do not preserve stretch/padding semantics. Do not wire them into stretch-sensitive styles without runtime layout validation or proper Nine-Patch assets.

## Verification

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Unit tests, AAPT2/Gradle compilation and device rendering must be executed in the project toolchain before claiming runtime validation.
