# `split_config.xxxhdpi` — framework controls batch 011

## Intake

10 files inspected individually. Six unique control states were redesigned as new Chat+ VectorDrawable assets. Four were exact duplicates of resources already catalogued in batch 010 and are recorded by SHA-256 without duplicate resource creation.

## New designs

| Source | New resource | Redesign |
|---|---|---|
| `abc_btn_check_to_on_mtrl_000.png` | `chatplus_framework_checkbox_checked_idle.xml` | Layered teal square with pale check |
| `abc_btn_check_to_on_mtrl_015.png` | `chatplus_framework_checkbox_checked_pressed.xml` | Deeper pressed surface, brighter check |
| `abc_btn_radio_to_on_mtrl_000.png` | `chatplus_framework_radio_checked_idle.xml` | Teal ring with solid center |
| `abc_btn_radio_to_on_mtrl_015.png` | `chatplus_framework_radio_checked_pressed.xml` | Pressed ring with inset highlight |
| `abc_btn_switch_to_on_mtrl_00001.9.png` | `chatplus_framework_switch_thumb_on_idle.xml` | Three-layer teal thumb |
| `abc_btn_switch_to_on_mtrl_00012.9.png` | `chatplus_framework_switch_thumb_on_pressed.xml` | Four-layer pressed thumb |

## Exact duplicates

- `abc_scrubber_control_to_pressed_mtrl_000.png` → `chatplus_framework_scrubber_pressed_compact`
- `abc_scrubber_control_to_pressed_mtrl_005.png` → `chatplus_framework_scrubber_pressed_large`
- `abc_spinner_mtrl_am_alpha.9.png` → `chatplus_framework_spinner`
- `abc_switch_track_mtrl_alpha.9.png` → `chatplus_framework_switch_track`

All four source SHA-256 digests match the existing manifest entries. No new vectors were created for them.

## Compatibility and status

Original AppCompat resources are untouched. New resources have unique `chatplus_framework_` names. The two switch-thumb source files use nine-patch filenames; the new vectors are independent resources, not replacements for the original nine-patch drawables. Style wiring is not claimed.

- Source files inspected: 10/10.
- New vector resources authored: 6/6.
- Exact duplicates identified: 4/4.
- Manifest and audit expectations updated to 95 total vectors.
- Unit tests, AAPT2/Gradle and device rendering remain separate, not-run checks.
