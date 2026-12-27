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
| Framework UI assets | 22 |
| **Total** | **104** |

Batches 002–012 contain source provenance and redesign notes. The catalog separates reusable icons, health illustrations and framework controls. Light/dark and pressed/idle states remain distinct.

## Batch 012

Nine additional assets were redesigned: two generic payment marks, four text-field states, one middle text-selection handle, and two scrubber assets. A folder screenshot was used only to establish context and was not treated as an asset. The generic payment marks are original Chat+ artwork and do not reproduce the Google Pay wordmark.

The six source images named `.9.png` were converted into separate vectors only. VectorDrawable does not preserve nine-patch stretch and content-padding metadata; do not wire these replacements into stretch-sensitive framework styles until layout behavior has been verified or proper nine-patch assets have been authored.

## Verification

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Unit tests, AAPT2/Gradle compilation and device rendering must be executed in the project toolchain before claiming runtime validation.
