# split_config.xxxhdpi — redesigned framework UI batch 010

Eight source images were supplied. Their dimensions, byte lengths and SHA-256 digests were recorded.

- chatgpt_health_connect_permissions_health_connect.webp is byte-identical to the Health Connect icon catalogued in batch 009 (SHA-256 cc927e767bf83c551b22f4bc90e74b7c740207b4829bfb1ea1a2b76908beb138). It is recorded as a duplicate; no second resource was created.
- Seven distinct AppCompat/framework assets were redesigned as new Chat+ VectorDrawable resources. Original framework resources are not overwritten.

## Redesigns

| Source | New resource | Design change |
|---|---|---|
| Text selection handle right | chatplus_framework_text_select_handle_right.xml | Layered cyan/teal directional grip |
| Text selection handle left | chatplus_framework_text_select_handle_left.xml | Mirrored grip with matching layered finish |
| Tab indicator | chatplus_framework_tab_indicator.xml | Teal double-stroke active marker |
| Switch track | chatplus_framework_switch_track.xml | Three-layer teal capsule |
| Spinner | chatplus_framework_spinner.xml | Geometric three-tone downward chevron |
| Scrubber pressed 005 | chatplus_framework_scrubber_pressed_large.xml | Four-layer blue interaction disc |
| Scrubber pressed 000 | chatplus_framework_scrubber_pressed_compact.xml | Compact three-layer blue interaction disc |

## Compatibility

The source names include .9.png, but the uploaded raster files do not expose usable nine-patch stretch/padding markers in the inspected border pixels. To avoid fabricating nine-patch metadata, the redesigned assets are new vector resources under the chatplus_framework_ namespace. Original AppCompat resources remain untouched. Wiring these replacements into a theme/style is a separate integration step and is not inferred from resource creation alone.

## Verification

- 8/8 source files inspected.
- 7 new vectors authored with source dimensions retained as viewport dimensions.
- 1 exact duplicate recorded.
- Manifest and audit expectations expanded to 89 total vector resources.
- Unit tests, AAPT2/Gradle and device rendering remain separate runtime checks.
