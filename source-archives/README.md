# Source archives — preserved intake

This directory is the canonical index for original ZIP batches supplied for Chat+ analysis.

- `archive-manifest.json` records exact file sizes, ZIP entry counts, expanded sizes, SHA-256 and CRC results.
- [Unified provenance index](provenance/index.json) adds the recovered 48-archive intake, exact-byte member receipts, commit hints, APK evidence and integration-file fingerprints. No original ZIP payload has been uploaded by this step.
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

All 39 unique indexed archives (41 upload submissions; 2 exact duplicates) passed ZIP CRC validation. None of their contents were executed during intake.


## Batch 004 — mobile agents, game-dev, private network and security tooling

Dziesięć kolejnych unikalnych ZIP-ów zostało sprawdzonych pod kątem CRC i bezpieczeństwa metadanych. Łącznie: 1 655 wpisów, 1 272 pliki regularne i 33 740 805 bajtów po rozpakowaniu. Pełna ocena znajduje się w `../docs/integrations/batch-004-ecosystem-assessment.md`, a hashy i decyzje archiwów w `archive-manifest.json`.

Najważniejsze decyzje: Mobile MCP pozostaje kandydatem na kontrolowany adapter urządzeń; MINI-MOBILE-7 jest osobnym laboratorium LTE/5G; GameDev Agent 1.1.0 jest główną wersją referencyjną; OpenHack wymaga osobnego odizolowanego i autoryzowanego runnera. TermuxToNethunter, rs-module i SearchSploit installer pozostają w kwarantannie.

W tej partii nie uruchomiono żadnego kodu i nie rozpakowano payloadów. 1 221 plików nadal wymaga indywidualnego przeglądu. ZIP-y nie są fizycznie przechowywane jako Git blobs; manifest nie oznacza uploadu binariów.


## Batch 005 — DGX/OMEGA-X, game development, MCP and security research

10 new ZIPs; CRC 10/10 PASS. 65,492 entries, 55,709 regular files, 956,182,605 expanded bytes. SHA-256 was generated for every regular member and is attached to the session as `batch-005-file-inventory.json` (not yet a repository file).

11 symlinks were found: one in Walker and ten in WASD-Engine. Both archives are quarantined from generic extraction. CVE-2022-27255 research and StrykerOSS remain defensive references only; no exploit or pentest execution. WASD is GPL-3.0-only developer preview with broad execution capabilities. AETHER-FORGE declares proprietary/all rights reserved and needs rights confirmation. DGX/OMEGA-X V2 is engineering documentation, not proof of physical DGX deployment or verified weights.

Detailed assessment: `../docs/integrations/batch-005-ecosystem-assessment.md`. Original ZIP binaries are not stored in Git by this index.


## Batch 006 — local AI, memory, neuro-model and security labs

Eight unique archives indexed: Universal Brain Model (Meta), a separate Aevov analysis repository, Atomic Chat, Episodic Memory, Heretic, Pentest Labs, PocketPentester and HTB CPTS study notes. CRC 8/8 PASS; 7,751 entries; 6,966 regular files; 330,820,630 expanded bytes. Metadata preflight found no traversal paths, absolute paths, symlinks, encrypted entries, special files or NFC/casefold collisions. No code was extracted or executed.

See `../docs/integrations/batch-006-ecosystem-assessment.md`.


## Batch 007 — chat UI, liquid neural networks, Blackwell and gaming

Ten nowych archiwów: Senacula Shape Studio, Chat UI, Liquid AI docs, LNNrs, CfC, NCPS, NVIDIA GPU quickstart, serverless gaming agent, KubeRay GPU LLM quickstart i vLLM speculative decoding Blackwell. CRC 10/10 PASS; 2,218 wpisów; 1,851 plików regularnych; 147,018,487 B po rozpakowaniu. Preflight bez traversal, symlinków, szyfrowania, plików specjalnych i kolizji nazw. Kod nie był uruchamiany.

Zob. `../docs/integrations/batch-007-ecosystem-assessment.md`.


## Batch 008 — PAULA X and Zenoh

10 pozycji zgłoszonych; 9 ZIP dostępnych. Trzy nowe unikalne archiwa (PAULA, PAULA_X_PRODUCTION_PACKAGE_v1.0.0, Zenoh) i sześć exact duplicates z Batch 007. Jedna pozycja speculative-decoding nie była dostępna pod podaną ścieżką. CRC 9/9 PASS; dwa symlinki w Zenoh powodują status WARN dla preflight metadanych. Raport: ../docs/integrations/batch-008-ecosystem-assessment.md.
