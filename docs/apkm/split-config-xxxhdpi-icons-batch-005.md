# `split_config.xxxhdpi` — redesigned icon batch 005

## Intake result

Ten uploaded files were inspected. Nine are new unique assets. The tenth, `codex_ui_subagent_sprout_wheel_dark.webp`, has the exact same SHA-256 as the dark Sprout Wheel source already received in batch 004; it is recorded as a duplicate and does not create a second resource or overwrite the existing design.

## Nine new redesigned assets

| Source | New visual treatment |
|---|---|
| `codex_ui_subagent_sprout_light.webp` | Eight-part radial sprout with alternating leaf planes and a fresh green palette |
| `codex_ui_subagent_sprout_dark.webp` | Dark botanical radial mark with brighter inner leaf facets |
| `codex_ui_subagent_sprout_bud_light.webp` | Six-leaf bud/rosette with pale center and layered green petals |
| `codex_ui_subagent_sprout_bud_dark.webp` | Deep-green bud with high-contrast lime facets |
| `codex_ui_subagent_seafoam_tide_light.webp` | Three-lobed tide symbol with separated translucent-looking facets |
| `codex_ui_subagent_seafoam_tide_dark.webp` | Dark seafoam three-lobe mark with mint highlights |
| `codex_ui_subagent_seafoam_light.webp` | Concentric water-drop / tide emblem in a mint disc |
| `codex_ui_subagent_seafoam_dark.webp` | Dark-mode concentric tide emblem with contrasting rings |
| `codex_ui_subagent_lilac_mist_weave_light.webp` | Four-way woven lilac knot with a light central crossing |

All nine are independent VectorDrawable XML resources. Light and dark assets remain separate. The duplicate Sprout Wheel source is retained in provenance metadata only; the prior vector is not duplicated.

## Provenance and checks

The manifest records the exact source filename, byte length, SHA-256, pixel dimensions, dp dimensions and destination path for each new asset. It also records the duplicate intake and its exact matching digest.

The catalog now contains 45 vectors: 13 widget, 3 external, 5 reaction, 1 onboarding and 23 subagent assets.

- Source files inspected: 10/10.
- New unique vector assets authored: 9/9.
- Duplicate source detected by exact SHA-256: 1/1.
- XML/path validator and unit tests: updated, not executed in this remote-only edit.
- AAPT2/Gradle compilation and Android rendering: NOT RUN.

Run the repository checks:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```
