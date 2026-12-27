# `split_config.xxxhdpi` — redesigned icon batch 003

## Deliverables

Ten newly supplied assets have individual Android VectorDrawable resources:

| Source asset | Redesign |
|---|---|
| `dots_reaction_thumbs_down.webp` | Amber/coral layered negative reaction, distinct from the thumbs-up |
| `dots_reaction_laugh.webp` | Yellow laughing face with cyan tears and expressive mouth |
| `dots_reaction_heart.webp` | Multi-layer pink heart with highlight and depth |
| `dots_reaction_exclamation.webp` | Paired cyan alert marks with separated dot bases |
| `dots_reaction_check.webp` | Lime approval check with a darker dimensional underlay |
| `dots_onboarding_microsoft.webp` | Four-pane Microsoft onboarding mark with separated white channels |
| `codex_ui_subagent_wisteria_light.webp` | Light wisteria rosette with central agent node |
| `codex_ui_subagent_wisteria_lattice_light.webp` | Light geometric lattice diamond |
| `codex_ui_subagent_wisteria_lattice_dark.webp` | Dark high-contrast lattice variant |
| `codex_ui_subagent_wisteria_dark.webp` | Dark wisteria rosette with central node |

## Design and compatibility

- Reactions are redesigned as separate assets and retain their original semantic meanings.
- The four Wisteria variants remain separate resources; light/dark and lattice/non-lattice are not collapsed into a single drawable.
- Intrinsic dimensions follow the supplied xxxhdpi pixel dimensions at 4 px per dp.
- Vector files are newly authored; uploaded WebP files and vendor APK members remain unchanged.

## Provenance

The icon manifest records each source filename, exact byte length, SHA-256, source pixel dimensions, dp dimensions and destination vector path.

## Validation

- Vector structure, XML, dimensions, path command arity, colors, source metadata, unique paths and symlink rejection are covered by `tools/vendor_icon_audit.py`.
- The expanded validator expects 26 vectors: 13 widget, 3 external, 5 reaction, 1 onboarding and 4 subagent resources.
- Unit tests for this expanded set: **NOT RUN in this execution**.
- AAPT2/Gradle compilation and Android device rendering: **NOT RUN**.

Run locally:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```
