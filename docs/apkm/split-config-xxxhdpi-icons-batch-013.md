# split_config.xxxhdpi — framework surfaces and list states, batch 013

## Intake and classification

Ten files received and inspected.

Nine files are valid raster assets and have been redesigned as separate Chat+ VectorDrawable resources:

| Source family | New resource | Redesign |
|---|---|---|
| Scrubber control OFF | chatplus_framework_scrubber_off.xml | Aqua-ring thumb with inset mint core |
| Popup background | chatplus_framework_popup_surface.xml | Layered pale surface, fine teal edge and top highlight |
| Hard-key menu panel | chatplus_framework_hardkey_panel.xml | Deep blue-green panel with inset surface |
| List selector disabled — light | chatplus_framework_list_disabled_light.xml | Soft neutral disabled state |
| List selector disabled — dark | chatplus_framework_list_disabled_dark.xml | Dark-surface disabled state |
| List pressed — light | chatplus_framework_list_pressed_light.xml | Mint pressed tile |
| List pressed — dark | chatplus_framework_list_pressed_dark.xml | Deep teal pressed tile |
| List long-pressed | chatplus_framework_list_longpressed.xml | High-contrast teal long-press state |
| List focused | chatplus_framework_list_focused.xml | Focus ring with inset focus core |

The tenth file, `abc_list_divider_mtrl_alpha.9.png`, is not a valid PNG Nine-Patch source: its payload decodes as WEBP, RGB, 1536×1536. Its extension and `.9.png` naming do not match its actual encoding. It was excluded from generated resources and recorded in `rejected_source_assets` with SHA-256 evidence. A correct divider source is required before redesigning it.

## Nine-Patch constraints

The popup, hard-key panel and list-state sources are named as Nine-Patch images. The new vectors are independent redesigned assets; they do not carry Android Nine-Patch stretch regions or content padding. Do not substitute them in stretch-sensitive styles without explicit layout validation or creation of proper nine-patch PNG replacements.

## Provenance and verification

- 9 valid image assets catalogued and redesigned.
- 1 mislabeled WEBP excluded, with source hash and decode facts recorded.
- Framework UI vector group increased from 22 to 31.
- Total catalog increased from 104 to 113 vectors.
- Original AppCompat files remain untouched.
- Unit tests, AAPT2/Gradle compilation and device rendering remain required before runtime validation.
