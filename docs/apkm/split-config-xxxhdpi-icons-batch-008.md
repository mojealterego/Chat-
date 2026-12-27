# `split_config.xxxhdpi` — redesigned icon batch 008

## Intake and redesign

Ten supplied images were inspected and redesigned as individual Android VectorDrawable resources. Seven belong to the subagent theme family; three are general Chat+ UI utility symbols and are catalogued separately.

| Asset family | Variants | New design |
|---|---|---|
| Bloom | light, dark | Four-petal bloom with a distinct central orbit |
| Bloom Orbit | dark | Compact radial flower with an orbital core |
| Apricot | light, dark | Layered apricot rosette with faceted petals |
| Apricot Pinwheel | light, dark | Four-direction pinwheel with a crisp central crossing |
| Remote Globe | single | Segmented globe with meridian and latitude bands |
| Machine Cloud | single | Layered cloud silhouette with a compact machine-base accent |
| Lightning Bolt | single | Three-layer electric bolt with dark edge, bright body and highlight |

## Deliverables

- 10 individually authored vector files.
- Seven new `subagent_icons` manifest entries.
- Three new `utility_icons` entries; these are not misclassified as subagent theme variants.
- Exact source SHA-256, byte count, pixel dimensions and derived dp dimensions.
- Updated audit rules, regression tests and catalog.

The inventory now contains 75 vector resources: 13 widget, 3 external, 5 reaction, 1 onboarding, 50 subagent and 3 utility icons.

## Verification

Source metadata inspected: 10/10. Vector XML authored: 10/10. Remote GitHub commit and tree verification are performed after commit. Unit tests, Python compilation, AAPT2/Gradle compilation and device rendering are separate checks and are not claimed as passed.

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```

Original uploaded WebP files and vendor APK members remain unchanged. The new vectors are Chat+ resources derived from the supplied references.
