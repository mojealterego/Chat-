# `split_config.xxxhdpi` — Chat+ icon and health asset redesign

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
| **Total** | **82** |

Batches 002–010 contain source provenance and redesign notes. The catalog separates reusable vector icons from health empty-state illustrations. Light and dark illustrations remain distinct.

## Batch 010

Seven framework UI assets were redesigned as new Chat+ vector resources; the repeated Health Connect mark was SHA-256 deduplicated. See split-config-xxxhdpi-icons-batch-010.md.

## Batch 009

- Repeated Remote Globe, Machine Cloud and Lightning Bolt source files were SHA-256 deduplicated; no duplicate resources were added.
- Added a distinct Bolt on Bolt utility symbol.
- Added two redesigned Health brand/integration marks.
- Added four theme-specific health zero-state vector illustrations (content/account × light/dark).

## Verification

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Unit tests, AAPT2/Gradle compilation and device rendering must be executed in the project toolchain before claiming runtime validation.
