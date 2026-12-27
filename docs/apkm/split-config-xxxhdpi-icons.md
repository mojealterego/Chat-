# Chat+ — icon and framework asset redesign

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
| Framework UI assets | 39 |
| **Total** | **121** |

Batches 002–016 contain source provenance and redesign notes. The catalog separates reusable icons, health illustrations and framework controls. Light/dark, RTL, pressed/idle and density-qualified variants remain independently addressable.

## Batch 015

Adds a phone action glyph in `drawable-xhdpi-v4` and an RTL-specific spinner in `drawable-ldrtl-xxxhdpi-v17`. The prior generic spinner was not overwritten. The validator now accepts one XML file inside a valid qualified drawable resource directory, while still rejecting nested paths and traversal.

## Batch 016

Adds separate Glance switch ON/OFF thumb vectors and a fingerprint dialog error vector in `drawable-anydpi-v24`. The binary XML sources were decoded for dimensions and geometry; the switch states retain their distinct horizontal positions.

## Verification

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Android resource compilation and device rendering must be executed in the project toolchain before claiming runtime validation.
