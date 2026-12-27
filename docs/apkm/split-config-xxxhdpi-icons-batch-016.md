# split_config — Glance switch and fingerprint error, batch 016

## Source intake

Three Android binary XML (AXML) VectorDrawable resources were supplied from `res/drawable-anydpi-v24`. The accompanying screenshot is WebP-encoded and was used only to confirm the source folder; it is not an app asset.

| Source | Bytes | SHA-256 | Original dimensions |
|---|---:|---|---:|
| `glance_switch_thumb_on.xml` | 1,536 | `75d93af382f9ebe807da4886f83e30583263b9cd0cc59f6241eb2f86d91b423a` | 40×26 dp, viewport 40×26 |
| `glance_switch_thumb_off.xml` | 1,548 | `c768cc5dde63b5d6601dd9a158152473807298f6280da918747944d20a767450` | 40×26 dp, viewport 40×26 |
| `fingerprint_dialog_error.xml` | 2,656 | `c2e2ce9acec72e910b0f4523714af2cffffdfc116c351f246e3639fbcde51c9f` | 24×24 dp, viewport 24×24 |

The three inputs are compiled binary XML, not textual XML. Their string pools and start-element attributes were decoded to verify dimensions, path geometry, switch-thumb translation and fingerprint error layers. Original files are preserved by provenance hashes; they are not rewritten in place.

## New Chat+ vectors

| Meaning | New resource | Design treatment |
|---|---|---|
| Glance switch ON thumb | `chatplus_framework_glance_switch_thumb_on.xml` | Active teal thumb, subtle dark depth, high-contrast check glyph |
| Glance switch OFF thumb | `chatplus_framework_glance_switch_thumb_off.xml` | Neutral light thumb, dark depth, restrained slate center mark |
| Fingerprint dialog error | `chatplus_framework_fingerprint_dialog_error.xml` | Deep blue-green field, coral error ring and alert mark, teal biometric arc |

All resources remain in `drawable-anydpi-v24`; the two switch states preserve distinct horizontal thumb positions and the original 40×26 logical geometry.

## Audit and verification

- Binary AXML intake: **3/3 decoded and hashed**.
- Resource metadata: **3/3 dimensions and source-folder qualifiers recorded**.
- New VectorDrawable resources: **3/3 created**.
- Manifest framework UI count: **39**.
- Total vector catalog: **121**.
- Unit tests, Python compilation, AAPT2/Gradle and Android device rendering: **NOT RUN**.

Run in the project toolchain:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```
