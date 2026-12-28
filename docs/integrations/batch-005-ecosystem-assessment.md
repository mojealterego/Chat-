# Batch 005 — DGX/OMEGA-X, game-development systems, MCP and security research

Data intake: 28 December 2026  
Target repository: `mojealterego/Chat-`, branch `main`.

## 1. Intake result

- 10 unique ZIP archives; no exact duplicate among this batch.
- 65,492 ZIP entries; 55,709 regular files.
- 956,182,605 expanded bytes (about 956.2 MB).
- Archive byte total: 506,749,965 bytes.
- ZIP CRC: 10/10 PASS.
- Path preflight: no traversal or absolute paths, no encrypted/special entries, no NFC/casefold collisions, no compression ratio above 500:1.
- **11 symlinks found:** 1 in Walker and 10 in WASD-Engine. Those archives are quarantined from generic extraction.
- No code, installer, PoC, executable or supplied script was run. ZIP members were read as streams to calculate SHA-256; no filesystem extraction was performed.

A complete per-member SHA-256 inventory is attached to the session as `batch-005-file-inventory.json` (55,709 records). It is not yet a repository file. A hash proves identity, not safety or a completed code review.

## 2. Archive register

| Archive | Files | Expanded | License / decision |
|---|---:|---:|---|
| cve-2022-27255-stryker-main.zip | 21 | 30.99 MB | defensive reference only; QUARANTINED |
| strykerapp-main.zip | 1,296 | 100.75 MB | GPL-3.0; QUARANTINED from product runtime |
| DGX_B200_OMEGAX_PAKIET_WIELOTOMOWY_V2.zip | 67 | 2.02 MB | PENDING; engineering documentation |
| walker-main.zip | 100 | 0.43 MB | symlink; QUARANTINED from generic extraction |
| everything-game-dev-code-main.zip | 1,358 | 148.70 MB | PENDING; broad agent/skill collection |
| awesome-gamedev-agent-skills-main.zip | 355 | 8.17 MB | LICENSE + NOTICE; PENDING |
| GameFactory-3A-main.zip | 1,274 | 9.71 MB | Apache-2.0; PENDING |
| opengame-main.zip | 23,447 | 404.80 MB | Apache-2.0; PENDING |
| WASD-Engine-main.zip | 27,778 | 250.52 MB | GPL-3.0-only fork + upstream MIT notices; symlinks; QUARANTINED |
| AETHER-FORGE-MCP-Core-v0.1.0.zip | 13 | 0.094 MB | proprietary / all rights reserved; PENDING rights confirmation |

## 3. Architectural findings

### 3.1 DGX B200 + OMEGA-X UNIFIED V2

The package contains 15 engineering volumes, 15 annexes A00–A14, standalone DOCX volumes, manifests and retained V1 reference material. The documentation covers the Digital-Life one-engine architecture, DGX B200 virtual twin, OMEGA-X L0–L12, weight/checkpoint governance, per-GPU memory planning, OTCM, Ω-NEXUS, proof plane, training/evolution, external TCB, API/ABI/event schemas, test matrix, SLOs and runbooks.

**Evidence boundary:** the master document explicitly labels itself engineering design/reference documentation, not a production deployment report. It states that checkpoint OX-Ultra 240.84B was not supplied or verified, physical DGX B200 was not available for tests, New Math Engine v65 remains NOT ACCEPTED in the source register, and some adapters/TCB are still designed rather than implemented. Preserve those distinctions. Do not mark hardware or model weights as verified.

### 3.2 Game production ecosystem

- **GameFactory-3A:** Apache-2.0 game-generation framework across UE5, Blender, Unity, Godot and three.js. It has agent skills, asset QA, model/operator/pipeline contracts, CPU test harnesses and engine adapters. It is a useful candidate for a production pipeline reference, but model providers and external services need separate adapters and credentials must remain outside source archives.
- **OpenGame:** Apache-2.0 full-stack agentic game/video studio. README advertises 25 playable templates, 22 local agents, game publishing and a hosted cloud option. It includes a large application, assets, templates, docs and multiple integrations. Separate the self-hosted path from paid/hosted providers and audit every third-party asset/license before reuse.
- **awesome-gamedev-agent-skills:** README claims 82 skills across 12 engines and a routing/Game Loop workflow. License and NOTICE are included. Compare its skill IDs and contracts with the previous Awesome GameDev Agent 1.1.0 and earlier skill packs; do not install overlapping routers or duplicate skills wholesale.
- **everything-game-dev-code:** broad multi-agent instruction/skill corpus. The 1,358-file sample is not yet reviewed for prompt injection, shell commands, copied prompts, license, scripts or overlap.
- **Walker:** agent-assisted workflow Game brief → Build → Playtest → Inspect → Revise → Export. README is explicit that publisher installs instructions into a separate game directory and does not itself create a playable game or complete an autonomous loop. The archive contains a symlink `CLAUDE.md`; quarantine until safe symlink-aware inspection.

### 3.3 WASD Engine / DeepSeek Harness

README describes an everything-is-a-plugin harness powered by Cordis, with profiles, web/desktop/TUI/SDK/ACP/headless modes and an extensible plugin system. It is explicitly a developer preview with breaking changes. `SAFETY.md` warns that it can execute model-generated code and commands, load third-party plugins, and access network/process/credential/file resources; sandboxing is not a guarantee of isolation.

License boundary: this fork is GPL-3.0-only while retaining upstream DeepSeek Harness MIT notices. The ZIP contains 10 symlinks. **Do not generic-extract or merge this tree into Chat+**. Treat architecture and plugin lifecycle as reference material until the full source, license obligations, threat model and compatibility are reviewed.

### 3.4 AETHER-FORGE MCP Core v0.1.0

A small Python 3.11 standard-library MCP server using STDIO and JSON-RPC 2.0, with an explicit tool allowlist and pure domain validators for narrative graphs, world-sector budgets, Android performance profiles, asset preflight and provenance. The source includes unit/protocol tests. Its own roadmap says AEF-001 is implemented and later stages (Unity adapter, Narrative IR, open-world model, Android performance adapter, asset pipeline, Unreal adapter, CI/CD and hardening) remain open.

**Critical rights gate:** `pyproject.toml` explicitly declares `Proprietary - All rights reserved`. Do not copy, redistribute or merge source until the rights holder and permitted use are confirmed. We can retain a factual interface assessment without treating this as an open-source dependency.

### 3.5 Security research and pentest tools

- **CVE-2022-27255 Stryker research:** firmware analysis, vulnerability detection, Ghidra scripts, PoC and device-specific exploit material. Keep for defensive vulnerability research and detection design only. Do not run exploit/PoC code or integrate it as an agent capability.
- **StrykerOSS Android app:** README describes a rooted Android pentest suite with chroot/QEMU, wireless attacks, handshake capture/cracking, HID injection, network scans, exploit dispatch and other offensive functions. GPL-3.0. Not a Chat+ runtime dependency. A future defensive inventory adapter must be read-only and restricted to authorized assets; no exploit dispatch, credential harvesting or wireless disruption.

## 4. Security and integration decisions

1. Preserve DGX/OMEGA-X documents as design inputs; every requirement must be mapped to a real repo, source pin, implementation, test evidence and acceptance criterion.
2. Keep active exploit and pentest capabilities out of normal agent tools. No PoC execution during intake.
3. Treat Walker and WASD as symlink-bearing archives; never unpack with a generic extraction routine.
4. Keep WASD isolated due to GPL-3.0-only, developer-preview status and broad execution permissions.
5. Keep AETHER-FORGE source out of redistributed code until proprietary rights are confirmed.
6. GameFactory-3A/OpenGame/skill packs are candidates, not dependencies. Prefer common contracts and adapters over importing multiple complete agent runtimes.
7. Do not put third-party API keys, model credentials, signing material or service tokens into Git, archives or generated manifests.
8. No hardware verification is inferred from DGX B200 virtual twin documentation or simulations.

## 5. Remaining work

- 55,709 member hashes are recorded; this is not 55,709 completed reviews.
- Source-level review remains pending for all non-quarantined packages.
- Resolve symlink targets and their intended semantics before any extraction of Walker/WASD.
- Inspect nested archives (including `dgx_b200_virtual.zip`) as independent intake objects before use.
- Verify licenses and third-party asset provenance in OpenGame/GameFactory/skill corpora.
- Confirm rights for proprietary AETHER-FORGE.
- No source code was merged into Chat+ and no package was installed or executed.

