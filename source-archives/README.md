# Source archives — preserved intake

This directory is the canonical index for original ZIP batches supplied for Chat+ analysis.

- `archive-manifest.json` records exact file sizes, ZIP entry counts, expanded sizes, SHA-256 and CRC results.
- `../roadmap.md` tracks review, integration decisions and acceptance gates.
- `../docs/integrations/per-file-work-log.md` tracks file-level review status.

## Binary storage status

The source ZIP payloads have **not** been committed as Git blobs in this repository yet. The available GitHub write connector can create text files/blobs but does not expose a binary upload or Git LFS object-upload operation. One file, `Rozpakowane_APK.zip`, is 103,315,362 bytes and exceeds GitHub's 100 MB regular Git file limit. Do not create fake LFS pointer files or claim that the archives are present.

Required completion path: enable Git LFS for this repository and upload the exact original ZIP files from the user's local checkout, verifying each uploaded object against the SHA-256 in `archive-manifest.json`. If Git LFS is unavailable, use a durable object store/release asset and keep the exact immutable URL plus SHA-256 here. No archive is split or modified.

## Batch 003 — communication and Skype repositories

Eight new unique archives were indexed; two re-uploads (`ion-intl-tel-input-master.zip` and `dcache-master.zip`) match Batch 002 by SHA-256 and are not duplicated in the canonical archive list. The batch includes OnlineSimBot, VirtualPhoneNumber, non-VoIP OTP marketing notes, a Flutter Skype Clone repository, reverse-engineered legacy Skype source, Skype documentation, Skype for Business documentation and Skype4Py.

See:
- `../docs/integrations/batch-003-communication-assessment.md`
- `archive-manifest.json` for hashes, sizes, duplicate submissions and review decisions.
- `../roadmap.md`, section 11, for implementation gates.

**Public binary upload safeguard:** OnlineSimBot contains a non-empty token-shaped value in `src/token.txt`; the original archive is not eligible for public binary upload until this is verified and sanitized in a distribution copy or kept in private storage. The Skype Clone archive contains a Firebase configuration belonging to its upstream project and APK files; they must not be reused as Chat+ credentials or binaries. The reverse-engineered Skype source archive has no recognized license and remains quarantined.

## Current binary status

The canonical `source-archives/` folder contains manifests and documentation, not the original ZIP payloads. The available GitHub connector can write text files but does not expose a binary Git/LFS upload or release-asset upload operation, and this runtime has no `git-lfs` executable or authenticated local Git push configuration. Therefore the exact ZIPs are still **not stored** in GitHub. Do not treat manifest entries as uploaded files. Required path: upload originals to Git LFS or an external private/object store after credential review, then verify every SHA-256.

All 29 unique indexed archives (31 upload submissions; 2 exact duplicates) passed ZIP CRC validation. None of their contents were executed during intake.


## Batch 004 — mobile agents, game-dev, private network and security tooling

Dziesięć kolejnych unikalnych ZIP-ów zostało sprawdzonych pod kątem CRC i bezpieczeństwa metadanych. Łącznie: 1 655 wpisów, 1 272 pliki regularne i 33 740 805 bajtów po rozpakowaniu. Pełna ocena znajduje się w `../docs/integrations/batch-004-ecosystem-assessment.md`, a hashy i decyzje archiwów w `archive-manifest.json`.

Najważniejsze decyzje: Mobile MCP pozostaje kandydatem na kontrolowany adapter urządzeń; MINI-MOBILE-7 jest osobnym laboratorium LTE/5G; GameDev Agent 1.1.0 jest główną wersją referencyjną; OpenHack wymaga osobnego odizolowanego i autoryzowanego runnera. TermuxToNethunter, rs-module i SearchSploit installer pozostają w kwarantannie.

W tej partii nie uruchomiono żadnego kodu i nie rozpakowano payloadów. 1 221 plików nadal wymaga indywidualnego przeglądu. ZIP-y nie są fizycznie przechowywane jako Git blobs; manifest nie oznacza uploadu binariów.
