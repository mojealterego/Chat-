# Base/open/values — CVR resource catalog intake

## Source evidence

The supplied `strings.commonMain.cvr` was preserved byte-for-byte at:

`apkm/source-assets/base/open/values/strings.commonMain.cvr`

- Format marker: `version:0`
- Source size: 122 bytes
- SHA-256: `d07f2781878cfd46bb9205bdd0e9b4ac6e66ca551a98e1af99b8361899a4de55`
- Entries: 2

| Opaque key | Decoded value | Placeholder |
|---|---|---|
| `__________________________` | `Haptics available: %1$s` | `%1$s` |
| `____________________` | `Hello world` | none |

The keys are intentionally retained exactly. They may be generated resource identifiers referenced by compiled Kotlin Multiplatform/Compose code. Renaming them or copying them into Android `strings.xml` without tracing references could break runtime lookup.

## Audit implementation

- `tools/cvr_catalog_audit.py` strictly parses version 0 catalogs.
- Base64 is validated; decoded values must be strict UTF-8.
- File, line, key and decoded-value sizes are bounded. Directory intake is capped at 5,000 catalogs and 64 MiB total; each file remains capped at 4 MiB. File reads are capped at `MAX_FILE_BYTES + 1` and reject non-regular files; `O_NOFOLLOW` is used where the platform supports it.
- Duplicate keys, malformed records, invalid UTF-8, NUL values and unsupported versions fail closed.
- The recursive audit accepts a directory tree, discovers `.cvr` files deterministically, and records the Android `values[-locale]` qualifier. Different translations for the same key in different locales are valid; conflicting definitions are errors only within the same locale.
- The tool is read-only and does not rewrite source catalogs. JSON report output is rejected when it resolves to an input catalog or is itself a symlink.

Run:

```bash
python -m unittest tests.test_cvr_catalog_audit -v  # 12 test cases
python tools/cvr_catalog_audit.py apkm/source-assets/base/open
```

## Source-set limitation

Two uploads were presented under the same filename. The mounted source available for this intake contains one 122-byte payload. The second source-set copy cannot be distinguished from the first using the available mounted file alone. Therefore this record does not claim that both `1.base/open/values` and `2.base/open/values` were independently compared. Supply distinct source bytes or paths to complete that comparison.

## Integration decision

This is external APK/source-resource evidence, not Chat+ product localization. It is therefore kept under `apkm/source-assets`, not inserted into Chat+'s own Android resources. A future integration requires call-site/reference tracing, placeholder compatibility checks and localization ownership review.
