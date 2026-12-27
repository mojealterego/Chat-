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
| Framework UI assets | 34 |
| **Total** | **116** |

Batches 002–014 contain source provenance and redesign notes. The catalog separates reusable icons, health illustrations and framework controls. Light/dark and pressed/idle states remain distinct.

## Batch 014

Three additional resources were redesigned: commit/search API, contextual action bar shadow surface, and share-pack surface. Two inputs are Nine-Patch sources; their new vectors do not retain stretch/padding semantics and must not be used as drop-in replacements without layout validation.

## Audit integrity

The cumulative manifest and audit expectation now both count 34 framework resources and 116 total vectors.

## Verification

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Unit tests, AAPT2/Gradle compilation and device rendering must be executed in the project toolchain before claiming runtime validation.
