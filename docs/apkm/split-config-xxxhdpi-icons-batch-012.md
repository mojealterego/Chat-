# split_config.xxxhdpi — redesigned framework UI batch 012

## Intake

Ten files received: two generic payment wordmarks, four text-field nine-patch images, one middle text-selection handle, two scrubber nine-patch images, and one folder screenshot used only as contextual inventory evidence.

The screenshot is not treated as an asset and is not included in the drawable catalog.

## Redesigns

Nine unique source assets were redesigned as new Chat+ VectorDrawable resources:

| Source | New resource | Redesign |
|---|---|---|
| Generic Pay light | chatplus_framework_pay_mark_light.xml | New Chat+ payment mark in a light-surface palette; does not reproduce the Google Pay wordmark |
| Generic Pay dark | chatplus_framework_pay_mark_dark.xml | Matching light-mark variant for dark surfaces |
| Search text field default | chatplus_framework_textfield_search_idle.xml | Teal baseline with refined inactive field treatment |
| Text field default | chatplus_framework_textfield_idle.xml | Soft neutral field with blue focus cue |
| Search text field activated | chatplus_framework_textfield_search_active.xml | Higher-contrast teal active baseline |
| Text field activated | chatplus_framework_textfield_active.xml | Strong teal active field state |
| Middle selection handle | chatplus_framework_text_select_handle_middle.xml | Redesigned three-layer aqua selector grip |
| Scrubber track | chatplus_framework_scrubber_track.xml | Neutral track with blue accent |
| Scrubber primary | chatplus_framework_scrubber_primary.xml | Blue progress track with brighter highlight |

All nine new resources use the `chatplus_framework_` namespace. Original AppCompat resources remain unchanged.

## Nine-patch handling

The four text-field images and two scrubber images use `.9.png` names. The uploaded raster borders were not imported as replacement nine-patch files. New vector drawables are separate assets and do not claim to preserve Android nine-patch stretch/padding semantics. Before wiring them into framework styles, the Android project must validate their intrinsic sizing and layout behavior; if stretchable fields are required, create and test explicit nine-patch replacements instead.

## Provenance and verification

- 9/9 unique source images inspected; source byte lengths, dimensions and SHA-256 recorded in the manifest.
- 1 JPEG screenshot inspected as context only; not catalogued as a drawable.
- 9 new VectorDrawable XML files authored.
- Framework UI icon group increased from 13 to 22.
- Total catalog increased from 95 to 104 vectors.
- Original framework resources were not overwritten.
- Unit tests, AAPT2/Gradle compilation and device rendering are still required before runtime validation.

