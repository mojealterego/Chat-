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
| Framework UI assets | 42 |
| **Total** | **124** |

Batches 002–017 contain source provenance and redesign notes. The catalog separates reusable icons, health illustrations and framework controls. Light/dark, RTL, pressed/idle and density-qualified variants remain independently addressable.

## Batch 016

Adds Glance switch ON/OFF thumb vectors and a fingerprint dialog error vector in `drawable-anydpi-v24`. Binary XML sources were decoded for dimensions and geometry; switch thumb states retain distinct horizontal positions.

## Batch 017

Adds three call-control vectors in `drawable-anydpi-v21`: video-call answer, voice-call answer and decline. All preserve the source 24dp size, 20×20 viewport and `autoMirrored=true` behavior. The auditor enforces auto-mirroring where manifest metadata declares it.

## Verification

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Android resource compilation and device rendering must be executed in the project toolchain before claiming runtime validation.
