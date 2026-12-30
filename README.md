# Chat+

Chat+ is an independent AI workspace. The repository is being built as a first-party product, not as a re-label of another vendor's signed APKs.

## Product direction

- Independent Android application ID: `io.github.mojealterego.chatplus`.
- Provider-agnostic architecture; each AI provider must be an explicit adapter.
- User-controlled context, history and memory.
- Source transparency and clear separation between model output, retrieved evidence and local data.
- Offline-safe draft handling, conflict-aware persistence and explicit error/retry states.
- Measured quality goals: task success, factuality, p50/p95/p99 latency, token and network use, memory, battery and frame time.

"1000× better" is an engineering ambition, not a measured claim. It will be tested against a repeatable baseline before any comparative claim is made.

## Android application

The first-party Android module is under `android/app`. It includes an independent application ID, Jetpack Compose shell, reducer-driven UI states, Chat+ theme, vector/adaptive icons and 13 complete string bundles.

The local-model manager can inspect GGUF files in Hugging Face repositories, resolve and pin a model revision, queue direct HTTPS downloads through WorkManager, resume partial files, verify expected size and optional LFS SHA-256, and store model weights in app-private storage. An optional Hugging Face read token is encrypted using Android Keystore. Local runtime settings are validated and persisted.

**Inference is not yet implemented.** The GGUF files can be discovered and downloaded, but llama.cpp/llama.rn native runtime integration is still required before Chat+ can execute a local model. See [GGUF and Hugging Face architecture](docs/models/gguf-huggingface.md).

## Engineering validation

- [Chat+ Android shell validation record](docs/validation/chatplus-shell-validation.md)

Run local checks:

```bash
bash tools/verify_chatplus.sh
python -m unittest discover -s tests -v
```

## APK intake and audit

The supplied APK splits belong to package `com.openai.chatgpt`. Their binaries are preserved byte-for-byte and are used only for static analysis. They are not Chat+ source code and are not rebranded by changing labels or signing metadata.

- [Part 001 report](docs/apkm/initial-batch-001-file-by-file.md)
- [Part 002 report](docs/apkm/initial-batch-002.md)
- [Part 003 per-file report](docs/apkm/initial-batch-003.md)
- [Complete APKM package audit](docs/apkm/package-audit-2632129.md)
- [Per-file review ledger for the eight external archives](docs/integrations/per-file-work-log.md)
- [Non-extracting per-file ZIP inventory tool](tools/external_archive_inventory.py)
- [Hardened Termux/NetHunter and SearchSploit adapters](integrations/)

- [Full manifest payload and SHA-256 index](apkm/package-audit-2632129.json)
- [Combined split inventory](apkm/all-splits-index.json)
- [Original release metadata](apkm/source-metadata-2632129.json)

The APKM folder contains 36 verified configuration splits, 3 additional payload assets and 3 META-INF control files. Compose Multiplatform CVR string catalogs are preserved and audited read-only with `tools/cvr_catalog_audit.py`; see [base/open/values intake](docs/apkm/base-open-values-cvr-audit.md). The signed manifest declares 40 payloads; 39/40 are present and match their SHA-1 digests. The only missing payload is `base.apk`. All 36 splits pass individual structural, ZIP, image and ELF checks. The original signed files remain unchanged.

The APKM folder audit is complete for the files received. The package installation set remains **INCOMPLETE** until `base.apk` is available. The separate `APK` folder is not included in this audit.

## Roadmap and source archive intake

- [Unified implementation roadmap](roadmap.md)
- [Original ZIP archive intake directory](source-archives/README.md)
- [Archive SHA-256 manifest](source-archives/archive-manifest.json)
- [Unified provenance registry and verification](source-archives/provenance/README.md)
- [Roadmap 0.5 verification record](docs/validation/provenance-0.5.md)
- [Batch 003 source archive folder index](source-archives/batch-003/README.md)

## External tool and Agent Skills intake

- [Assessment of all eight supplied archives](docs/integrations/external-tool-assessment.md)
- [Batch 002 assessment: Antigravity, Open-IOV, Twilio, SMS-MAN, phone input and dCache](docs/integrations/batch-002-architecture-assessment.md)
- [Batch 002 exact ZIP inventory and SHA-256 provenance](docs/integrations/batch-002-archive-inventory.json)
- [Batch 003 communication and Skype archive assessment](docs/integrations/batch-003-communication-assessment.md)
- [GameDev Agent Skills routing and integration contract](docs/integrations/gamedev-agent-skills.md)
- [Machine-readable archive inventory](docs/integrations/external-archive-inventory.json)
- [Safe ZIP intake auditor](tools/external_archive_audit.py)

All eight source archives passed ZIP CRC validation. No supplied executable, APK, native library, exploit PoC or installer was executed. High-risk and license-restricted projects are kept out of the Android app until a separate integration and licensing review is complete.

- [OpenHack findings import boundary](tools/security/finding_import.py)


## Batch 008 technical implementation review

- [Batch 008 assessment](docs/integrations/batch-008-ecosystem-assessment.md)
- [Batch 008 technical review and hardening results](docs/integrations/batch-008-technical-review.md)
- [PAULA X isolated integration boundary](integrations/paula-x/README.md)
- [Zenoh integration assessment](integrations/zenoh/README.md)
- [Transport-neutral Kotlin domain port](android/app/src/main/java/io/github/mojealterego/chatplus/domain/transport/TransportContract.kt)
- [Transport contract tests](android/app/src/test/java/io/github/mojealterego/chatplus/domain/transport/TransportContractTest.kt)

PAULA hardening is supplied as a patch against the isolated source package; it is not merged into the Android runtime. Zenoh remains an optional future adapter because the published Kotlin binding's Android minSdk and session-close lifecycle must pass compatibility and device gates first.

## Konsolidacja Chat+ (2026-12-30)

Jedna aplikacja z nawigacją 23 modułów w szkielecie Android
(`gamebuilder/android/`): **Pulpit, Czat, Agenci, Przeglądarka,
Workflow, Game Builder, App Builder, Foto, Wideo, Głos, Modele,
MCP, Chmura BYOK, Szukaj, Pamięć, Zadania, Notatki, Kalendarz,
Integracja 235, Prywatność, Ustawienia, Wydajność, Wydanie**.
Pełny stan: [docs/STATUS.md](docs/STATUS.md), audyt repo:
[docs/AUDYT-REPO.md](docs/AUDYT-REPO.md). Testy modułów
(chatcore + Game Builder + App Builder): 384/384.

- `gamebuilder/` — plan MVP 1–10 zamknięty: JSON IR, walidator
  i walidatory QD, GDD 16 sekcji, Kreator Gier, eksporter Godot
  Tryb 0, Sandbox Preview, kartridż `.oxg` z bramką wydania,
  audio PL i zgody głosowe, adaptery BYOL.
- `appbuilder/` — JSON IR aplikacji, Kreator (6 archetypów),
  eksporter Kotlin/Compose, paczka offline `.oxa`.
- `chatcore/` — katalog i menedżer modeli GGUF (SHA-256
  fail-closed), czat lokalny, MCP, lekki RAG/pamięć, głos,
  foto (EXIF, kolejka), wideo (EDL), rejestr assetów i NOTICE.
- Integracja wszystkich wymienionych repozytoriów: **235/235**
  w falach 30/79/95/31
  ([docs/INTEGRACJA-WSZYSTKICH.md](docs/INTEGRACJA-WSZYSTKICH.md),
  [docs/INTEGRACJA-PODSUMOWANIE.md](docs/INTEGRACJA-PODSUMOWANIE.md)).
  37/37 pozycji z atrybucją przypiętych wersją; copyleft tylko
  za zaporą IPC/MCP albo własny zamiennik.

Demo Python (stdlib, 0 zł, offline):

```bash
python3 -m gamebuilder.agents "brief gry"
python3 -m unittest discover -s gamebuilder/tests
python3 -m unittest discover -s appbuilder/tests
python3 -m unittest discover -s chatcore/tests
```

Czeka na: przebudowę APK i test na urządzeniu, intake wag GGUF
(SHA-256 per wariant) i build natywny llama.cpp JNI/NDK
(przypięty `f7b4d5d`) — do tego czasu czat działa na mocku
fail-closed; TTS po intake licencji. LICENSE własnego kodu Chat+:
Andrzej zdecydował 2026-12-30 — kontynuować bez LICENSE;
pliku LICENSE nie dodajemy.
