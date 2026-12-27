# Source archives — preserved intake

This directory is the canonical index for original ZIP batches supplied for Chat+ analysis.

- `archive-manifest.json` records exact file sizes, ZIP entry counts, expanded sizes, SHA-256 and CRC results.
- `../roadmap.md` tracks review, integration decisions and acceptance gates.
- `../docs/integrations/per-file-work-log.md` tracks file-level review status.

## Binary storage status

The source ZIP payloads have **not** been committed as Git blobs in this repository yet. The available GitHub write connector can create text files/blobs but does not expose a binary upload or Git LFS object-upload operation. One file, `Rozpakowane_APK.zip`, is 103,315,362 bytes and exceeds GitHub's 100 MB regular Git file limit. Do not create fake LFS pointer files or claim that the archives are present.

Required completion path: enable Git LFS for this repository and upload the exact original ZIP files from the user's local checkout, verifying each uploaded object against the SHA-256 in `archive-manifest.json`. If Git LFS is unavailable, use a durable object store/release asset and keep the exact immutable URL plus SHA-256 here. No archive is split or modified.

All 11 archives passed ZIP CRC validation. None of their contents were executed during intake.
