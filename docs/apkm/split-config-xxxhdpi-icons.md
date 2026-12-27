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
| Framework UI assets | 13 |
| **Total** | **95** |

Batches 002–011 contain source provenance and redesign notes. The catalog separates reusable icons, health illustrations and framework controls. Light/dark and pressed/idle states remain distinct.

## Batch 011

Six new framework vectors: checked checkbox idle/pressed, checked radio idle/pressed, and switch thumb on idle/pressed. Four uploaded assets were exact SHA-256 duplicates of existing scrubber, spinner and switch-track sources and were recorded without creating duplicate resources.

## Verification

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Unit tests, AAPT2/Gradle compilation and device rendering must be executed in the Android project toolchain before claiming runtime validation.
