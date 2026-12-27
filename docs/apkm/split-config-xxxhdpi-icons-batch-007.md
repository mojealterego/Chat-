# `split_config.xxxhdpi` — redesigned icon batch 007

## Intake and redesign

All ten uploaded images are unique source assets. Each received an individual, newly drawn Android VectorDrawable; none was merely renamed or copied. Original WebP uploads remain immutable.

| Family | Variants | Design direction |
|---|---:|---|
| Lagoon Cross Tide | dark | Deep teal quadrant emblem with a bright cross-axis |
| Coral Pop | light, dark | Layered circular coral bloom with contrasting inner core |
| Coral Pop Knot | light, dark | Four-way interlocking knot with a distinct central weave |
| Coral Pop Clover | light, dark | Four rounded petals with a high-contrast center |
| Clear Sky Vortex | light, dark | Concentric blue vortex with a directional central sweep |
| Clear Sky Swell | light | Layered aqua swell with a four-direction flow |

## Deliverables

- 10 independent vector resources under `android/app/src/main/res/drawable/`.
- Manifest entries with exact source filenames, byte lengths, SHA-256 digests, pixel dimensions and logical dp dimensions.
- Batch-specific regression test and updated catalogue counts.

The catalogue now contains 65 vectors: 13 widget, 3 external, 5 reaction, 1 onboarding and 43 subagent assets.

## Verification status

- Uploaded source metadata inspected: 10/10.
- New vector XML authored: 10/10.
- Resource manifest updated: yes.
- GitHub tree and commit verification: performed after commit.
- Unit tests, Python compileall, AAPT2/Gradle and device rendering: not run in this remote edit; no PASS claim is made for those steps.

Run locally:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```
