# split_config.xxxhdpi — commit-search and surface assets, batch 014

## Intake

Three source files were inspected and independently identified by byte length, decoded format, dimensions and SHA-256:

| Source | Bytes | Dimensions | Format |
|---|---:|---:|---|
| `abc_ic_commit_search_api_mtrl_alpha.png` | 224 | 96×96 | PNG / LA |
| `abc_cab_background_top_mtrl_alpha.9.png` | 237 | 72×72 | PNG / LA |
| `abc_ab_share_pack_mtrl_alpha.9.png` | 286 | 48×48 | PNG / LA |

## New designs

| Source | New resource | Redesign |
|---|---|---|
| Commit/search API | `chatplus_framework_commit_search_api.xml` | Search lens with a commit-direction arrow, layered cyan lens and blue handle |
| CAB background top | `chatplus_framework_cab_top_surface.xml` | Controlled bottom shadow stack with a restrained cyan highlight |
| Share pack background | `chatplus_framework_share_pack_surface.xml` | Elevated compact surface with a connected three-node sharing glyph |

All three are separate Chat+ VectorDrawable assets. The original framework resources are not overwritten.

## Nine-Patch semantics

The CAB and share-pack sources use `.9.png`. The two vectors are visual redesigns only; VectorDrawable does not retain Nine-Patch stretch regions or content padding. Manifest entries explicitly set `source_nine_patch=true`, `vector_preserves_nine_patch=false` and `requires_layout_validation_before_style_wiring=true`. Do not wire these vectors into stretch-sensitive styles as drop-in Nine-Patch replacements. Create and test proper `.9.png` replacements if flexible scaling is required.

## Audit correction

The manifest already contained 31 framework UI vector resources, while the audit tool still expected 13. This made a full audit fail even though the batch manifests and previous test assertions counted 31. Batch 014 corrects the expected framework count to 34 and updates the total catalog to 116.

## Verification

- Source files inspected: 3/3.
- New vector files authored: 3/3.
- Source byte counts, formats, dimensions and SHA-256 recorded: 3/3.
- Nine-Patch limitations explicitly recorded: 2/2.
- Auditor/test cumulative counts aligned to 34 framework assets and 116 total vectors.
- Unit tests, Python compilation, AAPT2/Gradle and device rendering are not claimed as run in this remote GitHub edit.

Run:

```bash
python -m unittest discover -s tests -p 'test_vendor_icon_resources.py' -v
python tools/vendor_icon_audit.py
python -m compileall -q tools tests
```
