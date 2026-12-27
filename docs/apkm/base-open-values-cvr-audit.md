# CVR resource catalogs — intake and audit

## Earlier single-file intake

The separately supplied `strings.commonMain.cvr` from `base/open/values` remains preserved byte-for-byte at:

`apkm/source-assets/base/open/values/strings.commonMain.cvr`

It is external APK/source-resource evidence, not Chat+ product localization. It is not copied into Chat+'s own Android resources.

## Batch 001 — `base.zip`

The first archive batch was inspected without extracting or modifying the APK payload. Only `.cvr` resources under Compose Multiplatform `composeResources` were selected for the focused catalog audit.

| Metric | Result |
|---|---:|
| ZIP entries in original archive | 5,080 |
| Total uncompressed archive size | 108,803,392 bytes |
| CVR catalogs | 874 |
| CVR source bytes | 737,531 |
| CVR string records | 10,925 |
| Resource modules | 15 |
| `values*` locale folders represented | 68 |
| Duplicate-key occurrences preserved | 5,226 |
| Structural/locale warnings | 1 |

Source archive SHA-256:

`ce33d170ba4473c723e7c2a33d678cb670faa1bb01625c0ea8eb3758ae1f4234`

Preserved CVR subset SHA-256:

`8683c41d1aa36588e3ba098da20cd31ba157885b318cd1103a53a2ffb5c1ed9d`

## Findings

- All 874 CVR files were decoded as strict UTF-8, had the `version:0` header, valid record structure and valid Base64 values.
- No empty resource values, NUL characters, disallowed control characters, or non-NFC values were found.
- The catalogs contain repeated opaque keys. There are 5,226 repeated-key occurrences across 469 files. These are retained in original order; they are not treated as parser errors and no entry is dropped.
- Locale comparisons are scoped to the same resource module. A translation in another locale is not a conflicting definition.
- For catalogs with matching entry counts, opaque key order and positional-placeholder multisets match the default catalog. Placeholder order may legitimately change in translated sentences, so the audit compares placeholder multisets rather than textual order.
- One locale completeness warning remains: `com.openai.kmp.platform.design.resources/values-pt-rBR/strings.commonMain.cvr` contains 1 record while the default catalog contains 61. This is reported, not auto-filled or overwritten. It may be a deliberate partial locale override; runtime fallback semantics must be confirmed before treating it as a defect.
- Two modules contain only a default catalog in this archive: `com.openai.apps.app.base.impl.kmp.resources` and `com.openai.kmp.platform.dev.notification.impl.resources`. Their lack of localized variants is recorded, not silently classified as missing translations.

## Audit implementation

`tools/cvr_catalog_audit.py` supports individual `.cvr` files, recursive directory scans, and ZIP archives. It provides:

- strict UTF-8/Base64/version/record validation;
- preservation and reporting of repeated opaque keys;
- per-module, per-locale grouping;
- entry-count, opaque-key-order and placeholder-multiset comparison against the default locale;
- bounded file, archive, catalog-count, entry-count and decompression limits;
- ZIP path-traversal, duplicate catalog path, symlink and encrypted-entry rejection;
- deterministic reports with SHA-256 hashes;
- read-only source handling and guarded JSON report output.

Run:

```bash
python -m unittest tests.test_cvr_catalog_audit -v
python tools/cvr_catalog_audit.py base.zip --json cvr-audit.json
```

The audit returns `WARN` when locale completeness or placeholder/key-sequence checks need review. A warning is not silently converted to `PASS`.

## Integration decision

These catalogs are third-party APK resource evidence. They remain isolated under `apkm/source-assets`; they are not merged into Chat+ product resources. Any future integration requires source-reference tracing, placeholder compatibility, locale fallback verification, ownership review and runtime regression tests. No source translation was machine-rewritten in this intake.
