# Provenance registry v1 (roadmap 0.5)

The canonical generated index is [index.json](index.json). It merges the existing archive manifest, the two legacy aggregate inventories (cross-checked against the manifest), the 48-archive intake receipt, APK release evidence, and the checked-in integration files. Original ZIPs remain external, unchanged and are never extracted or executed by this tool.

## Contract

- Archive identity is the SHA-256 of exact ZIP bytes, independent of name or branch label. The revision is that digest; a 40-hex ZIP comment is recorded separately as an **unverified upstream commit hint**, not an authenticated Git revision. A malformed historical digest is preserved as an unresolved receipt, not padded or silently ignored.
- An archive-level license declaration (or assessment and license-path candidates) is not file-level licensing. Unknowns remain null. File records inherit the source archive revision, declared license evidence and default decision. There is no implicit permission to copy code.
- Member reports are gzip-compressed JSON, keyed by archive digest. Each member is a seven-column array: `[ordinal, path, kind, size_bytes, sha256, status, reasons]`. Ordinal distinguishes even duplicate/path-conflicting entries. Status is `PENDING` (fingerprinted or directory, not reviewed) or `QUARANTINED` (rejected or parent quarantined); the default decision is no import pending provenance/rights/review. Reported hashes are never invented for directories, symlinks, unreadable files or rejected entries.
- Archived sources and reports with missing bytes are distinct from locally fingerprinted files. APK release rows preserve historical evidence; stored base64 META-INF bytes are decoded and rehashed locally. The APK base remains missing. Integration file fingerprints describe actual checked-in files, not asserted upstream byte equivalence.
- The complete status vocabulary is PENDING, PRESERVED, QUARANTINED, REVIEWED_NO_CHANGE and IMPROVED. A later content review may establish the last three where appropriate, with separate evidence. This intake tool never promotes a record to IMPROVED.

## Commands

From the repository root (Python 3.11+ on POSIX):

```bash
python tools/provenance_registry.py scan <archive-sha256> /trusted/path/original.zip
python tools/provenance_registry.py hints /trusted/path/archives
python tools/provenance_registry.py build
python tools/provenance_registry.py build --check
python tools/provenance_registry.py build --check --require-complete
python -m unittest discover -s tests -p test_provenance_registry.py -v
```

The scanner verifies archive length and SHA-256 on the same no-follow file handle used for member hashing, verifies ZIP entry count, records CRC/read failures and checks file timestamps after inspection. It rejects symlinks, traversal, special entries, both sides of name collisions, ancestor conflicts, excessive counts and invalid expansion ratios. The reports contain metadata only; treat them as receipts anchored by the Git commit, not signed attestations.

Consistency (`--check`) and completeness (`--require-complete`) are separate: a valid index can correctly report gaps. The latter fails for missing member reports, missing APK payloads, invalid archive receipts, rejected entries and legacy count conflicts. File-level licensing and review are additionally tracked as unresolved until verified; this tool does not certify third-party licenses or grant permission.

Rebuild after adding an original archive report or changing indexed integration files. The generated index and gzip receipts belong in the repository. Never replace an old original with a fresh download using the same filename. Rollback by reverting the implementation commit, not by rewriting branch history.
