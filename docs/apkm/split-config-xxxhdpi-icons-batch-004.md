# `split_config.xxxhdpi` — redesigned icon batch 004

## Scope

Ten new Codex subagent identity variants were individually redesigned as Android VectorDrawable resources. Light and dark assets remain separate, as do compass, ray, halo, base sunbeam and sprout-wheel motifs.

| Asset family | Variants | Redesign |
|---|---:|---|
| Wisteria compass | 2 | Four-axis compass rosette with central agent core |
| Sunbeam rays | 2 | Angular radial starburst with a distinct central node |
| Sunbeam | 2 | Layered eight-lobe sun rosette with a bright core |
| Sunbeam halo | 2 | Rounded halo flower with concentric central ring |
| Sprout wheel | 2 | Organic sprout petals around a circular hub |

## Design constraints

- Every source has its own output XML; no sprite sheet is used.
- Light and dark variants use different foreground/background contrast values.
- The 64px assets use 16dp intrinsic dimensions; 96px assets use 24dp at xxxhdpi.
- The original WebP files remain unchanged.
- Resource names are preserved by basename so the new vectors can be referenced without semantic renaming.

## Provenance

The manifest records source filename, exact bytes, SHA-256, source dimensions, logical dp size and vector destination for each asset.

## Validation

- Vector XML structure, dimensions, path commands, fill/stroke colors, unique resource mapping and symlink rejection are covered by the existing audit tool.
- Expected subagent resources: **14 total** (4 previous + 10 new).
- Expected complete audited vector set: **36**.
- AAPT2/Gradle compilation and Android device rendering remain separate checks and are not claimed here.

Run:
```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```
