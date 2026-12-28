# Rejestr pracy plik po pliku — osiem archiwów

## Korekta zakresu

Rzeczywista kontrola ośmiu przekazanych ZIP wykazała:

- 8 archiwów, 8/8 CRC PASS;
- 2 542 wpisy ZIP łącznie, w tym katalogi;
- 1 987 plików regularnych;
- 165 882 356 bajtów po rozpakowaniu;
- 81 885 067 bajtów skompresowanych.

Wcześniejsza odpowiedź podawała błędne wartości 2 296 plików i 13/14/18 testów bez wystarczającego rozdzielenia zakresów. Powyższe liczby pochodzą z ponownego odczytu wszystkich ośmiu archiwów.

## Zasada rozliczania

Każdy wpis regularnego pliku musi otrzymać osobny rekord SHA-256 i stan. Samo wystąpienie pliku w ZIP nie oznacza, że został ulepszony. Dopuszczalne stany:

- `IMPROVED`: zmiana w Chat+ została rzeczywiście wdrożona i przeszła test;
- `PRESERVED`: plik zachowano bez zmian, ponieważ jest licencją, materiałem źródłowym lub binarnym artefaktem wymagającym niezmienności;
- `QUARANTINED`: plik zablokowano z uzasadnieniem bezpieczeństwa/licencji;
- `REVIEWED_NO_CHANGE`: przeanalizowany, brak bezpiecznej lub uzasadnionej zmiany;
- `PENDING`: wymaga indywidualnej analizy lub dalszych testów.

Narzędzie `tools/external_archive_inventory.py` generuje pełny raport każdego wpisu bez rozpakowywania lub uruchamiania kodu. Raport zawiera ścieżkę, rozmiar, CRC, SHA-256 i przyczynę odrzucenia. Uruchomienie:

```bash
python3 tools/external_archive_inventory.py \
  /path/to/eight-archives/*.zip \
  --output build/external-archive-file-inventory.json
```

Nie wolno używać wildcardu, jeśli katalog zawiera inne archiwa niż te osiem przekazanych do tej partii.

## Rzeczywiste zmiany wykonane dotychczas

### TermuxToNethunter — 3 pliki

- `main.sh`: zastąpiony w `integrations/termux-nethunter/main.sh`; wymaga niezależnych SHA-256 i weryfikacji package ID, nie pobiera APK przez HTTP, nie odinstalowuje aplikacji, nie nadaje uprawnień, wymaga jawnego potwierdzenia instalacji.
- `README.md`: zastąpiony dokumentacją nowego bezpiecznego przepływu.
- `LICENSE`: niezmieniona; zachowujemy oryginalną licencję Apache-2.0.

### SearchSploit module — 3 pliki

- `install.sh`: zastąpiony instalatorem wymagającym oficjalnego origin i pełnego SHA commita; izoluje checkout pod katalogiem Chat+.
- `delete.sh`: zastąpiony usuwaniem ograniczonym do plików z markerem własności Chat+.
- `README.md`: zastąpiony dokumentacją instalacji i ograniczeń.

### rs-module — 8 plików

- `install.sh` i `delete.sh`: Chat+ otrzymał fail-closed odpowiedniki. Nie wykonują operacji uprzywilejowanych.
- `info.md`: zachowany jako dowód pochodzenia i deklaracji proprietary/telemetry.
- `extra/rs`, `extra/liblibrouter.so`: zablokowane; brak źródeł, licencji redystrybucyjnej i weryfikowalnego pochodzenia.
- trzy pliki `auth_*.txt`: zablokowane jako materiał uwierzytelniający/default credential lists.
- Nie oznaczam tych ośmiu plików jako „ulepszonych”; zostały ocenione i odpowiednio odizolowane.

### Pozostałe archiwa

- OpenHack: 300 plików; istnieje importer wyników i testy kontraktu, ale cały projekt nie został jeszcze portowany ani indywidualnie poprawiony.
- StrykerOSS: 1 296 plików; pełny projekt Android/GPL-3.0. Nie został skopiowany ani przebudowany jako część Chat+. Wymaga osobnego, plikowego audytu Android, root/chroot, JNI, aktualizacji, procesu i zasobów.
- CVE-2022-27255: 21 plików; materiały ofensywne są odseparowane. Do integracji kwalifikuje się defensywna analiza firmware; PoC i exploit nie będą uruchamiane.
- Awesome GameDev Agent Skills: 355 plików; wcześniejszy katalog/routing nie jest równoważny fizycznemu importowi i ulepszeniu wszystkich 355 plików.
- Awesome-AI-Hacking-Agents: 1 plik; wymaga indywidualnego przeglądu każdej referencji i jej licencji, zanim powstanie bezpieczny katalog.


### Awesome GameDev Agent Skills — 355 files

- 83/83 `SKILL.md` files were individually read for frontmatter structure; all have `name` and `description`, unique names, valid lowercase slug syntax and descriptions within the importer limit.
- The archive contains the Apache-2.0 license.
- `tools/gamedev_skill_pack.py` and `tests/test_gamedev_skill_pack.py` now implement safe validation and atomic, non-executable import of all 355 files with per-file SHA-256.
- The importer has not yet been run against the original ZIP as a repository installation. The remaining 272 non-skill files (tests, docs, assets and scripts) are preserved by the importer but have not individually been modified.


### StrykerOSS — 1 296 plików

- 1 157 plików tekstowych i 139 binarnych.
- Przeanalizowano krytyczne granice zaufania w `SetupThread.java`, `GuestFiles.java`, `InstallService.java` i `ExploitDbInstaller.java`.
- Wykryto ryzyka traversal przy ekstrakcji ZIP, brak limitów ekstrakcji, brak pinowania/checksum pobieranych narzędzi, destrukcyjne zastępowanie katalogów i brak transakcyjnego rollbacku.
- Raport: [stryker-file-review.md](stryker-file-review.md).
- Dodano niezależny, defensywny etap firmware triage w Chat+; nie wykonuje ekstrakcji, Ghidra ani exploitów.
- Pozostałe pliki Stryker wymagają indywidualnego przeglądu. Oryginalny projekt nie został jeszcze zmodyfikowany ani zbudowany.

## Status

Wdrożono pierwsze poprawki dla dwóch instalatorów i fail-closed ochronę dla rs-module. Dodatkowo dodano narzędzie per-file inventory oraz testy kontraktów bezpieczeństwa. **Cała partia nie jest ukończona**: pozostałe 1 973 pliki nadal wymagają osobnego rozliczenia i zmian tam, gdzie jest to prawnie i technicznie zasadne.

### CVE-2022-27255 archive — 21 files

- Reviewed the four defensive analysis entry points: two Ghidra scripts and two firmware analysis scripts.
- The original archive also contains exploit/PoC material; those files are not executed or imported into Chat+.
- Added the independent read-only firmware signature triage utility and five focused tests. It hashes the firmware and invokes Binwalk in signature-only mode, without extraction or exploit execution.
- The original 21 source/assets are not yet all individually modified; this archive remains in progress.

### Current verification boundary

A fresh inventory pass over the extracted inputs confirms 1 987/1 987 regular files have SHA-256 records, 1 819 are text-decodable and 168 are binary. All eight ZIP CRC checks pass. The newly added tests are committed but have not been executed in this session; no passing test count is claimed.

### APKM split stamp certificate sidecars — 10 files (2026-12-24)

All 10 newly received files were read as binary:
- `split_config.zh-stamp-cert-sha256`
- `split_config.xxxhdpi-stamp-cert-sha256`
- `split_config.xxhdpi-stamp-cert-sha256`
- `split_config.xhdpi-stamp-cert-sha256`
- `split_config.x86-stamp-cert-sha256`
- `split_config.x86_64-stamp-cert-sha256`
- `split_config.vi-stamp-cert-sha256`
- `split_config.uk-stamp-cert-sha256`
- `split_config.tvdpi-stamp-cert-sha256`
- `split_config.tr-stamp-cert-sha256`

Each is exactly 32 bytes. All ten payloads are byte-for-byte identical. The embedded 32-byte value is:
`3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`.

These are binary certificate-digest sidecars, not editable configuration or source. They were deliberately not rewritten. Added:
- `tools/apk_stamp_sidecars.py`: strict file-type/length/symlink validation, cross-split digest consistency, optional expected digest check, atomic JSON report.
- `tests/test_apk_stamp_sidecars.py`: seven focused test cases for valid files, malformed length/name, split mismatch, expected digest, symlinks and JSON output.

Important limit: this validates sidecar format and consistency only. It does not cryptographically verify APK signatures or prove that this digest belongs to the APK signer. That requires the APK files and Android signing verification, which belong to the later APK folder batch.



### APK stamp-certificate sidecars — 20 binary files

- Preserved 20 split sidecars byte-for-byte under `apkm/stamp-sidecars/`.
- The current upload batch contributed 10 files: `th`, `sv`, `ru`, `pt`, `pl`, `nl`, `ms`, `mdpi`, `ldpi` and `ko`.
- The preceding batch contributed 10 previously inspected files: `zh`, `xxxhdpi`, `xxhdpi`, `xhdpi`, `x86`, `x86_64`, `vi`, `uk`, `tvdpi` and `tr`.
- All 20 payloads are 32 bytes and byte-identical. Embedded digest: `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`; SHA-256 of each 32-byte payload: `1d9c2a02a93816ff5c7ae64f9aad02c23de49dc514620db1a7ad624d2a83679c`.
- Binary blobs are stored without UTF-8 conversion. The original source bytes are not normalized or rewritten.
- Added a machine-readable inventory and a separate audit report. Extended the validator with strict canonical filename checks and an optional expected-count guard.
- Scope limit: these checks do not prove APK signature validity or signer identity. The files are supplemental and are not counted as APKM MANIFEST.MF payload entries.


### GGUF resumable download hardening — 2026-12-25

- Extended `ResumeDecision.Append` with the exact body byte count and declared resource total parsed from `Content-Range`.
- The Worker checks HTTP body length, bytes received in the response, complete resource size, Hub-reported size and free storage before accepting a model.
- A partial response with unknown resource total is discarded and restarted when Hub size metadata is also unavailable; it cannot be finalized as a complete model.
- Introduced `ModelFileFinalizer`: only regular, non-symlink partial files from the same directory can replace a destination. The previous installed file is no longer deleted before a new download succeeds; replacement uses atomic move where supported.
- Added domain policy tests and a local smoke test for byte-range boundaries and verified file replacement. Android WorkManager instrumentation is still pending.


### GGUF partial-file symlink hardening — 2026-12-25

- Added `ModelPartialFile` to inspect and open `.part` files through NIO with `NOFOLLOW_LINKS`.
- Resume append requires the current regular-file size to match the saved offset; missing, symlinked, non-regular or changed files are rejected.
- The Worker no longer uses `FileOutputStream` on an unchecked path for resumable writes.
- Added focused JUnit and local Kotlin smoke coverage for symlink rejection, exact append offsets and truncate-on-fresh-download behavior.


### GGUF revision identity and cache hardening — 2026-12-25

- Partial-file names are now bounded hashes derived from both the target filename and the immutable Hugging Face commit SHA. Different revisions cannot share resumable bytes even when the Hub path and model filename are identical.
- The destination-keyed WorkManager unique-work name continues to serialize writers to one installed model path. Each request also carries a validated chatplus-revision:<commit-sha> WorkManager tag. The screen compares that tag through WorkInfo.tags with the selected pinned revision; a successful prior revision no longer disables the next revision's Download action.
- Stale partial cleanup is scoped by a destination hash and runs only after a successful install. It also removes the legacy unscoped filename.part file; it does not delete another model's partial in the same directory.
- Existing installed files are treated as a cache hit only when a valid Hub SHA-256 is present and the actual file hash matches. Equal size without a Hub hash is not a content identity and cannot suppress a requested download.
- Added domain smoke coverage for matching/mismatching hashes and invalid metadata, plus partial filename stability, revision separation, name length and cleanup isolation.
- Local Kotlin smoke results after these changes: download policy 38/38, finalizer 5/5, partial-file handling 15/15, request validation 14/14. Android Gradle/JUnit and WorkManager instrumentation remain unverified without the Android toolchain.


### WorkManager revision status contract correction — 2026-12-25

- Removed the unsupported WorkInfo.inputData access from the Compose screen. Worker input data remains private to the worker execution; the UI now reads public WorkInfo.tags.
- Added ModelDownloadRequestPolicy.revisionTagOrNull, which accepts only a full pinned commit SHA and normalizes it to lowercase.
- ModelDownloadWorker.enqueue now attaches the validated revision tag to each request. The UI distinguishes a finished older revision from the currently selected model revision without reading worker input payloads.
- Added JUnit and local smoke coverage for deterministic, case-insensitive tags and rejection of mutable branch references. The tag helper returns null for invalid input so Compose never throws while rendering untrusted Hub metadata.
- HuggingFaceApi now validates the returned commit SHA before building the model list; invalid metadata is rejected at the data boundary.


### Model storage root and destination symlink hardening — 2026-12-25

- Added `ModelStorageSafety` to validate direct-child model directories and resolve nested GGUF paths without following symlinks.
- `ModelStorage.root` now rejects symlinked external/internal model roots and falls back from an unsafe external root to app-private internal storage. Repository directories must be direct, non-symlink children of the validated root.
- `installedFiles` lists only regular non-symlink GGUF files.
- `ModelDownloadWorker` resolves every model path through the safety policy before and after creating nested parents; existing symlinks, non-directory parent segments and non-regular final entries are rejected.
- Installed-model hashing now uses NIO `FileChannel` with `NOFOLLOW_LINKS`, rejecting symlinked or non-regular hash inputs.
- Added six focused JUnit cases and a local smoke suite for direct-child rules, traversal, final/intermediate symlinks and target preservation. Full Android/WorkManager integration remains unverified until Gradle and the Android SDK are available.


### No-follow model content hashing — 2026-12-25

- Extracted SHA-256 hashing into `ModelFileIntegrity`, using `FileChannel` with `NOFOLLOW_LINKS`.
- The Worker uses the shared utility for installed-model cache checks, complete partials and downloaded model verification.
- Non-regular and symbolic-link hash inputs fail closed. Added three focused JUnit tests and five local smoke assertions, including the canonical SHA-256 for the byte string `abc`.


### Incremental GGUF stream storage guard — 2026-12-25

- Added `ModelDownloadPolicy.canWriteChunk`, a checked addition and bounds guard for each response block.
- Before every disk write, the Worker verifies available bytes, the declared total when known, and `Long` overflow. The guard remains active when both Hub size and HTTP Content-Length are unknown.
- Added eight focused JUnit assertions and eight smoke assertions for exact fit, insufficient disk, total-size overrun, unknown total, invalid inputs and counter overflow.
- Latest pure policy smoke suite: **38/38 PASS**.


### Model stream completion boundary — 2026-12-25

- A model cannot be installed after an unbounded response ends without a trusted size/hash boundary.
- A full HTTP 200 may use a positive Content-Length when Hub metadata is unavailable. A HTTP 206 response must declare a positive total resource size; its partial Content-Length alone does not establish end-of-file.
- Empty HTTP responses are not accepted as completion evidence.
- Invalid/unbounded response metadata raises a non-retryable response error and the revision-scoped partial is removed.
- Added domain policy coverage for Hub size, Hub SHA-256, HTTP Content-Length, unknown partial total and zero-length response. Current policy smoke count: **38/38 PASS**.


### Committed sidecar index regression coverage — 2026-12-25

- Added `tests/test_apk_stamp_sidecar_index.py` to the normal unittest discovery suite.
- The repository-bound test verifies that the exact 20 indexed sidecars exist, each is a regular non-symlink 32-byte file and each carries the audited digest and payload SHA-256.
- Negative cases cover a changed payload, an extra sidecar and a symlink.
- A 20-file staging mirror based on the verified common Git blob passed the index/name/size/digest/hash, tamper, extra-file and symlink checks. The checkout-bound unittest has not yet been executed against a local clone.


### Revision-aware model screen completion — 2026-12-25

- The UI now refreshes the selected model only when the completed WorkManager revision tag equals the currently selected pinned commit SHA.
- A successful job for an older revision remains visible as an older revision result and cannot trigger the selected revision's success callback.


### Symlink-safe installed model enumeration — 2026-12-25

- Replaced recursive File.walkTopDown enumeration with an explicit NIO DirectoryStream traversal.
- Symlink files and directories are skipped before recursion; the root itself must be a regular non-symlink directory.
- Every visited directory and returned file is checked against the canonical storage root. Results are sorted deterministically by normalized relative path.
- Added JUnit and local smoke coverage for an external model hidden behind a symlink directory, plus rejection of a symlink listing root.
- Local storage safety smoke coverage is now **11/11 assertions**. The JUnit suite remains committed but awaits the Android Gradle/JUnit environment.


### Hugging Face catalogue adapter hardening — 2026-12-25

- Bounded metadata and tree JSON responses to 4 MiB; strict UTF-8 decoder rejects malformed response bytes and the read byte count must equal Content-Length when declared.
- Disabled OkHttp automatic redirects for the provider adapter. HTTP errors are mapped to safe fixed messages rather than surfacing provider response bodies.
- Pagination parser now handles quoted commas, accepts only the `next` relation and validates HTTPS host, port, user-info, fragment and the exact tree endpoint path.
- Repeated page URLs, duplicate next links, overlong Link headers, more than 100 pages or more than 20,000 GGUF files fail closed.
- Identical file paths are deduplicated only when all parsed metadata agrees; conflicting metadata is treated as an invalid repository response.
- Added nine local-interceptor JUnit cases: pagination success, foreign origin, loop detection, invalid SHA, oversized/truncated JSON, status mapping, redirect refusal and duplicate conflict handling. The test implementation uses no live network request.
- Gradle/JUnit execution remains pending because this environment lacks the Android Gradle toolchain.


### Partial-file type validation — 2026-12-25

- `ModelPartialFile.openForWrite` now requires any existing path to be a regular non-symlink file in both append and truncate modes.
- Added JUnit and local smoke cases that reject a directory supplied as a partial-download file for both fresh write and resume.
- The model partial-file smoke suite is extended from 15 to **17 assertions**; the newly added assertions are committed and require a local rerun before the updated count is claimed as executed.


### Additional partial-file and provider-adapter validation — 2026-12-25

- `ModelPartialFile.openForWrite` rejects any pre-existing non-regular file in both append and truncate modes; two corresponding JUnit and local-smoke assertions are committed but await a fresh local execution.
- The Hugging Face JVM tests use exactly one test-scoped `org.json:json:20261213` implementation, avoiding Android's mocked `org.json` stubs in local JVM tests.
- Provider-adapter tests are committed with deterministic local OkHttp interceptors; they have **not** been executed because the Android Gradle/JUnit toolchain is unavailable.


### Hugging Face revision selector path validation — 2026-12-25

- The provider adapter now validates revision selectors as slash-delimited path segments before URL construction. Valid nested refs such as `refs/pr/12` remain supported; leading/trailing slashes, empty segments, dot and dot-dot segments are rejected.
- Added a no-network JUnit case that verifies six malformed selectors are rejected before the interceptor receives any request.
- The provider adapter test set now contains **10 deterministic JUnit methods**. All remain committed but **NOT RUN** because Gradle and the Android SDK are unavailable in this environment.


### Final partial-file smoke rerun — 2026-12-25

- Compiled `ModelPartialFile.kt` with the current 17-assertion `ModelPartialFileSmoke.kt` harness using `kotlinc`.
- Result: **17/17 PASS**, including symlink and directory rejection for both fresh writes and resumed appends, stable revision-specific names and scoped stale-partial cleanup.


### Relative Hugging Face pagination references — 2026-12-25

- `parseNextLink` resolves a relative URI-reference against the current tree-page URL instead of the host root.
- The success-path local interceptor test now uses a query-relative `?cursor=page2` next-page link and still checks the quoted comma in a Link parameter.
- Resolved links remain constrained to HTTPS, `huggingface.co`, port 443, no user-info/fragment and the exact repository tree path.


### APK stamp-certificate sidecars — third upload batch — 2026-12-25

- Read and hashed all 10 new uploaded files directly: `ja`, `iw`, `it`, `in`, `hu`, `hi`, `hdpi`, `fr`, `fi`, `et`.
- All 10 are exactly 32 bytes, carry embedded digest `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`, and have payload SHA-256 `1d9c2a02a93816ff5c7ae64f9aad02c23de49dc514620db1a7ad624d2a83679c`.
- Git blob SHA-1 is identical to the earlier 20 files: `02528b56d9e8e188cbeb90223515e44d12be0e41`. All 30 sidecars are byte-identical; original payloads were not transformed.
- Expanded the existing inventory from 20 to 30 paths and added per-batch file lists. No parallel index was created.
- Hardened the repository regression validator: the sidecar directory itself must be a non-symlink directory opened with `O_DIRECTORY`/`O_NOFOLLOW` where available; schema/count/size fields require exact integer types; booleans cannot masquerade as integers.
- Expanded negative tests for missing files, duplicate case-insensitive names, symlink directories and invalid expected counts.
- This remains a sidecar-format consistency result only. APK signature verification, signer identity and trust remain unverified.


### APK sidecar 30-file staging regression run — 2026-12-25

- Rebuilt a local staging inventory from the 10 actual uploaded payloads and 20 earlier sidecar names; all 30 were 32-byte, byte-identical files.
- Ran nine staging regression cases against the same validation contract: exact 30-file inventory, altered payload, unexpected file, missing indexed file, symlink sidecar, symlink directory, case-insensitive duplicate name, boolean sidecar count and boolean expected count.
- Result: **9/9 PASS**. This was a staging mirror test; it was not a test run against a local clone of the committed repository.
- The committed tests/test_apk_stamp_sidecar_index.py now contains the same nine regression cases. Its checkout-bound test remains pending a local clone run.


### APK stamp-certificate sidecars — fourth upload batch — 2026-12-26

- Read and hashed all six new uploaded files: `ar`, `arm64_v8a`, `armeabi_v7a`, `de`, `en`, `es`.
- All six are exactly 32 bytes and byte-identical to the existing 30 sidecars; payload SHA-256 remains `1d9c2a02a93816ff5c7ae64f9aad02c23de49dc514620db1a7ad624d2a83679c`.
- Expanded the canonical inventory and checkout-bound expected count from 30 to 36. Added explicit language, density and ABI split classifications to the machine-readable index.
- The original binary payloads were preserved byte-for-byte. The six names were missing from the prior index and are now included.
- Full checkout-bound execution remains pending; no PASS is claimed for a test not run against the repository checkout.


### APK sidecar inventory validator hardening — 2026-12-26

- Added a production index validator to `tools/apk_stamp_sidecars.py`; it reads the JSON index through a pinned no-follow directory descriptor and rejects duplicate JSON keys, non-standard numeric constants, malformed schemas, boolean-as-integer counts, incomplete/overlapping batches, invalid split-dimension partitions and unsupported signature-verification claims.
- The validator verifies the exact on-disk sidecar name set, each 32-byte payload, embedded digest and payload SHA-256, then confirms byte identity across the complete inventory.
- The CLI now supports `--index-dir` to validate an indexed inventory as one operation; the default indexed count is 36 and may be overridden explicitly.
- Hardened report output uses an exclusive temporary file, private mode 0600, fsync and atomic replacement through a no-follow directory descriptor. Sidecar files themselves remain immutable.
- Added regression coverage for boolean counts, a single path passed instead of a path collection, symlinked parent directories and symlink-safe report replacement. The checkout-bound production validator test is committed; remote checkout execution remains pending.
- Independent local staging mirror for the hardened sidecar implementation: 29/29 focused tests PASS, `compileall` PASS, and indexed CLI validation PASS. These are staging results, not a local clone execution of the current GitHub checkout.


## Batch 003 — communication, Skype and phone-number sources (2026-12-27)

### Archive-level intake

- 10 ZIP uploads passed CRC validation.
- 8 unique new archives; 2 exact SHA-256 duplicates of Batch 002 (`ion-intl-tel-input-master.zip`, `dcache-master.zip`).
- 5,716 ZIP entries / 5,300 regular files in the 8 new unique archives.
- 260,652,432 uncompressed bytes in the 8 new unique archives.
- No code, APK, EXE, DLL, bot, installer or PoC was executed.
- Canonical provenance is recorded in `source-archives/archive-manifest.json`; batch folder index: `source-archives/batch-003/README.md`.

### Targeted file-level review actually performed

The following source-defining files were opened and reviewed. This is a targeted review list, not a claim that every file in each archive has been individually reviewed.

| Archive | Files inspected | Findings / status |
|---|---|---|
| OnlineSimBot | `README.md`, `main.py`, `src/utils.py`, `src/vneng.py`, `src/token.txt`, `requirements.txt`, `LICENSE` | `QUARANTINED`. Telegram bot distributes public virtual numbers and retrieves shared inbox messages. README describes proxychains/Tor. `src/token.txt` contains a non-empty credential-shaped value and is excluded from public retention until checked/redacted. MIT license does not make the OTP-distribution behavior appropriate for Chat+. |
| VirtualPhoneNumber | `README.md`, `LICENSE` | `REVIEWED_NO_CHANGE`. Link catalogue only; no provider adapter or API implementation. Apache-2.0 marker present. |
| High-Delivery Non-VoIP | `README.md`, `AGENTS.md` | `QUARANTINED`. OTP verification marketing, no source implementation or recognized license; claims not independently verified. |
| Skype Clone | `Readme.md`, `LICENSE`, `pubspec.yaml`, `android/app/build.gradle`, `android/app/google-services.json` | `REVIEWED_NO_CHANGE`. MIT license; Dart SDK <3, Android target 28, legacy Firebase and Agora packages; includes APKs and upstream Firebase configuration. Use UX ideas only. Never copy upstream credentials/configuration or binaries. |
| skypeopensource2 | `README.md` plus ZIP metadata | `QUARANTINED`. README describes reverse engineering Skype 5.5; no license found; archive includes Windows EXE/DLL/PDB payloads. |
| skype-docs | `README.md`, `LICENSE`, `LICENSE-CODE` | `PRESERVED`. Documentation CC BY 4.0, code MIT per repository notices; preserve attribution and verify API lifecycle before implementation. |
| OfficeDocs Skype for Business | `README.md`, `LICENSE`, `LICENSE-CODE` | `PRESERVED`. Documentation CC BY 4.0, code MIT per README; historical business documentation. |
| Skype4Py | `README.rst`, `LICENSE.txt` | `REVIEWED_NO_CHANGE`. BSD-style terms; Python 2.x and legacy desktop client IPC; not Android-compatible. |

### Decisions

- Chat+ receives new domain contracts and native Jetpack Compose implementation for messaging, presence, receipts, attachments and calls. The old Flutter app is not copied into the product.
- Call signaling and media are separate ports. WebRTC/RTC choice remains a POC decision; the archived Agora 1.0.8 dependency is not adopted.
- SMS integrations are restricted to providers and phone numbers legally controlled by the user. Public shared OTP inboxes, bulk disposable-number acquisition and verification bypass are excluded.
- Skype consumer interoperability is not a target. Microsoft records Skype Consumer retirement on May 5, 2025 and Skype Number subscription termination in May 2026; Skype for Business Online was retired July 31, 2021.
- The complete 5,300-file manifest-level review and any source-code improvements remain `PENDING`. CRC and metadata inventory are not a substitute for per-file analysis, licensing review, tests or implementation.

### Remaining file work

1. Generate a SHA-256 record for each regular member of all 8 new archives and compare paths against prior batches.
2. Extract only allowlisted text/source files into a non-executable review workspace; never execute supplied artifacts.
3. Review all project source files, dependency manifests, lockfiles, build scripts, tests and license/NOTICE files; flag secrets, telemetry, dynamic downloads, shell commands and path handling.
4. For the Skype Clone sample, derive a clean feature checklist, then implement only approved behavior in existing Chat+ modules. Do not copy Firebase project settings or bundled APK files.
5. Keep every unlicensed, credential-like, executable, OTP-automation or reverse-engineered legacy payload in quarantine until its status is resolved.



## Batch 004 — 10 archiwów / 1 272 pliki regularne

### Inwentaryzacja i statusy

- 10/10 archiwów: CRC PASS.
- 1 655 wpisów ZIP: 1 272 pliki regularne + 383 katalogi.
- 33 740 805 bajtów po rozpakowaniu; 18 686 216 bajtów archiwów.
- Preflight: 0 traversal/ścieżek bezwzględnych, 0 symlinków, 0 encrypted entries, 0 plików specjalnych, 0 kolizji NFC/casefold, 0 ratio >500:1.
- Żaden skrypt, program, binarium ani instalator nie został uruchomiony; nie wykonano ekstrakcji.

Wygenerowano odrębny artefakt `batch-004-file-inventory.json` z SHA-256 każdego z 1 272 plików regularnych. Artefakt jest dołączony do bieżącej sesji, ale nie jest jeszcze plikiem repozytorium. Sam hash nie oznacza pełnego przeglądu.

| Status | Liczba plików | Znaczenie |
|---|---:|---|
| REVIEWED_NO_CHANGE | 35 | wybrane dokumenty, manifesty i pliki granic bezpieczeństwa przeczytane; bez zmian w Chat+ |
| PRESERVED | 6 | LICENSE/NOTICE zachowane jako artefakty prawne |
| QUARANTINED | 10 | skrypty/binarne payloady lub credential lists odseparowane |
| PENDING | 1 221 | wymagają indywidualnej analizy |

### Decyzje źródłowe

- **Mobile MCP:** README, LICENSE, manifest, SECURITY i wybrane pliki TypeScript przeczytane. Kandydat na ograniczony adapter urządzeń; deklaracja manifestu wskazuje `darwin`, więc host Android nie jest potwierdzony.
- **MINI-MOBILE-7:** wybrane dokumenty architektury, infrastruktury i legal gate przeczytane. Brak rozpoznanego LICENSE; fizyczny RF wymaga osobnej bramki prawnej/sprzętowej.
- **Awesome GameDev Agent 1.1.0:** wybrane pliki plugin/runtime/routing/provider/ledger/testy przeczytane; testów nie uruchamiano. Apache-2.0 + NOTICE.
- **Awesome GameDev Agent 1.0.2:** zachowany jako porównawcza wersja historyczna; 120 SKILL.md vs 133 w 1.1.0.
- **Awesome AI Hacking Agents:** tylko README z indeksem WIP; bez źródeł wykonywalnych, brak LICENSE.
- **OpenHack:** wybrane README, SECURITY, pentest-engine README, pyproject i skrypt budowania kontenerów przeczytane. AGPL-3.0 / engine AGPL-3.0-only; pozostały kod oczekuje na review.
- **Chatbot:** LICENSE, README i package.json przeczytane. Apache-2.0; szablon Next.js/React/Vercel AI SDK, nie zastępuje natywnej aplikacji Compose.
- **TermuxToNethunter:** `main.sh` odizolowany. Root, pobieranie przez HTTP, odinstalowywanie aplikacji i operacje destrukcyjne; QUARANTINED.
- **rs-module:** instalator, deinstalator, opis, binaria i listy uwierzytelniające QUARANTINED; źródło deklaruje proprietary software i możliwą telemetrię.
- **SearchSploit module:** skrypty instalacji/usuwania QUARANTINED; nieprzypięty clone ExploitDB i nieograniczone usuwanie katalogu/systemowego pakietu.

### Różnice Awesome GameDev Agent

Porównanie ścieżek wewnątrz obu ZIP-ów wykazało 313 plików wspólnych; 8 treści zmienionych; 31 nowych plików w 1.1.0; zero plików występujących wyłącznie w 1.0.2. Liczba plików `SKILL.md` wzrosła z 120 do 133. 1.1.0 pozostaje linią referencyjną; nie uznaje się jej za wdrożoną w Chat+.

### Status

Batch 004 jest wstępnie skatalogowany, ale **nie jest ukończony per-file**. 1 221 plików pozostaje PENDING. Nie przeprowadzono kompilacji, runtime tests, instalacji, testu na fizycznym Samsungu ani wdrożenia prywatnej sieci.


## Batch 005 — 10 archiwów / 55 709 plików regularnych

### Intake

- CRC: 10/10 PASS.
- 65 492 wpisy ZIP, 55 709 plików regularnych, 956 182 605 bajtów po rozpakowaniu.
- SHA-256 per member: 55 709 rekordów w artefakcie sesji `batch-005-file-inventory.json`; artefakt nie został jeszcze zapisany w repo.
- Preflight: 0 traversal/ścieżek bezwzględnych, 11 symlinków (Walker 1, WASD 10), 0 encrypted/special entries, 0 NFC/casefold collisions, maksymalny compression ratio 62.51.
- Nie wykonano ekstrakcji ani uruchomienia kodu.

### Decyzje

- **CVE-2022-27255 Stryker research:** README wskazuje firmware analysis, detection scripts, PoC i exploit specyficzny dla routera. QUARANTINED dla wykonania; tylko defensywna referencja.
- **StrykerOSS:** Android rooted pentest suite, GPL-3.0; README opisuje Wi-Fi attacks, handshake capture/cracking, HID injection, Nmap/Nuclei i exploit dispatch. QUARANTINED z produkcyjnego runtime.
- **DGX B200 OMEGA-X V2:** 15 tomów, 15 załączników, V1 i pakiet kodu. Dokumentacja sama deklaruje, że to design/reference, nie raport wdrożenia. Checkpoint OX-Ultra 240.84B i fizyczny DGX B200 niezweryfikowane.
- **Walker:** README opisuje game brief/build/playtest/inspect/revise/export; publisher instaluje instrukcje do osobnego katalogu, nie generuje automatycznie gotowej gry. 1 symlink `CLAUDE.md`; QUARANTINED z generic extraction.
- **Everything Game Dev Code:** 1 358 plików, szeroki zbiór agent/skill directories; PENDING dla licencji, skryptów, prompt injection, pochodzenia i duplikatów.
- **Awesome GameDev Agent Skills:** README deklaruje 82 skills/12 engines; LICENSE i NOTICE obecne; PENDING porównanie z wcześniejszymi GameDev packs.
- **GameFactory-3A:** Apache-2.0, framework asset/code generation dla UE5/Blender/Unity/Godot/three.js; PENDING zależności i asset provenance.
- **OpenGame:** Apache-2.0, duży game/video agent studio; PENDING oddzielenie self-hosted/cloud, usług płatnych, third-party assets i providerów.
- **WASD Engine:** 10 symlinków; GPL-3.0-only fork z zachowanymi upstream MIT notices. README deklaruje developer preview; SAFETY.md ostrzega o wykonywaniu kodu, pluginów i dostępie do sieci/procesów/credentials/files. QUARANTINED z generic extraction.
- **AETHER-FORGE MCP Core 0.1.0:** Python 3.11 stdlib MCP server, allowlist, validators, unit/protocol tests; pyproject deklaruje Proprietary - All rights reserved. PENDING potwierdzenia praw do kopiowania/redistribution.

### Status

Wygenerowano hash każdego pliku, ale nie ukończono pełnego source review. Nie zainstalowano ani nie scalono żadnego pakietu z Chat+; nie wykonano exploitów ani testów na DGX B200.


## Batch 006 — osiem nowych archiwów

- 8 ZIP, 8/8 CRC PASS; 7 751 wpisów; 6 966 plików regularnych.
- Wszystkie pliki regularne otrzymały fingerprint SHA-256; nie oznacza to ręcznego review każdego pliku.
- Wybrane README, LICENSE i manifesty pakietów odczytano selektywnie.
- 0 traversal, 0 ścieżek absolutnych, 0 symlinków, 0 wpisów szyfrowanych, 0 plików specjalnych, 0 kolizji NFC/casefold.
- Nie rozpakowano i nie uruchomiono kodu. Pełny review per-file: PENDING.
- Kandydaci: Atomic Chat (lokalna inferencja), Episodic Memory (pamięć/MCP), Pentest Labs (sandbox edukacyjny). PocketPentester: kwarantanna ofensywnego runtime.


## Batch 007 — dziesięć nowych archiwów

- 10 ZIP, 10/10 CRC PASS; 2 218 wpisów; 1 851 plików regularnych.
- Wszystkie pliki regularne otrzymały fingerprint SHA-256; fingerprint nie oznacza review każdego pliku.
- Selektywnie odczytano README, LICENSE, NOTICE i package metadata.
- 0 traversal, 0 ścieżek absolutnych, 0 symlinków, 0 szyfrowanych wpisów, 0 plików specjalnych, 0 kolizji NFC/casefold.
- Nie rozpakowano i nie uruchomiono kodu. Pełny review per-file: PENDING.
- Krytyczne: LNNrs deklaruje MIT w Cargo.toml, ale dostarcza GPL-3.0 LICENSE — kwarantanna licencyjna. Chat UI package jest private; brak potwierdzonej licencji root w selektywnie sprawdzonych plikach.


## Batch 008 — PAULA X, Zenoh i duplikaty

- 10 pozycji zgłoszonych; 9 archiwów ZIP dostępnych; 9/9 CRC PASS.
- 3 nowe unikalne archiwa; 6 dokładnych duplikatów SHA-256 z Batch 007; 1 archiwum niedostępne pod przekazaną ścieżką.
- 3 307 plików regularnych z 9 dostępnych uploadów otrzymało fingerprint SHA-256. Pełny review per-file: PENDING.
- Zenoh: 2 symlinki (ci/nostd-check/rust-toolchain.toml, zenoh/DEFAULT_CONFIG.json5); brak traversal, absolute paths, encrypted entries, special files i name collisions. Preflight WARN; brak ekstrakcji.
- Selektywnie odczytano dokumentację PAULA/PAULA X i Zenoh. Raporty testowe PAULA to twierdzenia źródłowych logów; nie uruchomiono ich ponownie w tej turze.
- Nie uruchomiono żadnego kodu. Nie wykonano integracji.


## Batch 008 — technical follow-up work

- PAULA source subtree vs production package: 388 vs 488 files; 387 common paths; 381 byte-identical; six changed; 101 production-only and one source-only.
- Production `MANIFEST_SHA256.txt`: 487/487 payload files match, zero missing/extra/mismatch.
- Provenance mismatch: package source_provenance hash does not match supplied PAULA.zip archive hash; lineage remains unverified.
- Applied temporary hardening patch: SQLite connection failure no longer gets masked by cleanup, DB/WAL/SHM are tightened to POSIX 0600 after regular-file checks, exported version aligned to project metadata.
- Selected Assurance/manifest/release tests: 46/46 PASS; compileall PASS. Full package suite timed out in Java/Swift backend compilation test; no overall suite PASS.
- Confirmed unresolved recovery edge: expired signed envelopes can remain pending; do not bypass TTL. Dead-letter/reconciliation contract pending.
- Added Kotlin transport domain port and fake tests: 8/8 pass using kotlinc 1.9.0/JDK 21 with local JUnit API shim. Android Gradle test run not performed.
- Zenoh: source symlinks not followed; official Android binding minSdk 30 conflicts with Chat+ minSdk 26. Close-path upstream fix merged to main but not present in reported latest release 1.10.2. No live Zenoh test.
- Full per-file review of all 1,688 new unique files remains PENDING.


## Batch 008 — second PAULA hardening patch

- Patch 0002 dodaje recovery-only decode, który weryfikuje HMAC i strukturę nawet po TTL, ale nie pozwala uruchomić handlera.
- Dziennik otrzymuje nieodwracalny status `expired` oraz wpis HMAC audit chain.
- Gateway dead-letteruje tylko zgodny message ID i identyczny digest wire; błędny HMAC pozostawia rekord pending i zgłasza błąd.
- Testy obejmują expired/dead-letter, brak handler execution, audit chain, mismatch wire i forged HMAC.
- Łączny wynik selektywnych suite po patchach 0001+0002: 50/50 PASS; compileall PASS.
- Patch 0002 jest przechowywany jako oddzielna poprawka; oryginalny ZIP nie został zmieniony.
