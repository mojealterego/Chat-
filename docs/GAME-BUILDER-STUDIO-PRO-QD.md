# Game Builder Studio PRO — wariant Quantic Dream (QD)

Data: 2026-12-30. Dokument źródłowy przesłany przez Andrzeja:
„Architektura i kompletna struktura projektu Android: Game Builder
Studio PRO" (wariant z bazą wiedzy Quantic Dream). Rozpisany
strukturalnie wiernie; liczby, wersje i daty poniżej są twierdzeniami
dokumentu, do weryfikacji u źródła / czystym buildem przed użyciem.

## Uwaga: dwa dokumenty o tej samej nazwie

To **drugi** dokument „Game Builder Studio PRO" w tym repozytorium.
Nie zastępuje pierwszego — uzupełnia go inną warstwą:

| | `docs/GAME-BUILDER-STUDIO-PRO.md` (pierwszy) | Ten dokument (QD) |
|---|---|---|
| Silnik AAA | Unreal Engine 5.8 + MCP, farma GPU | UE5 jako eksport/companion, nie fundament |
| Orkiestracja | LangGraph + CrewAI (backend Python) | 6 agentów MCP w aplikacji, routing lokalny/companion |
| Podgląd 3D | Google Filament 1.82.0, osadzony Godot 4 | Lekki viewport glTF 2.0 / PBR (`feature-scene-viewport`) |
| Szablon | „Człowiek Roku" (Cieszyn Noir), strukturalnie | Baza wiedzy Quantic Dream (DAG, QTE, PopCorn, budżety PBR) |
| Audio | Wwise/FMOD/MetaSounds, dubbing PL, haptyka serca | Google Oboe (niskie opóźnienia), eksport FMOD/Wwise/MetaSounds |
| Bezpieczeństwo | Schemat zgód głosowych, compliance UE | DataStore + Tink, walidator GGUF SHA-256, Play AI policy |
| Dostarczanie modeli | — | Play Asset Delivery / AI packs (≤1,5 GB, łącznie 4 GB) |
| Inferencja lokalna | Lokalny LLM z Chat+ (decyzja scalenia) | llama.cpp + Arm KleidiAI (CPU) oraz LiteRT-LM |

**Co z którego bierzemy** (rozstrzygnięcie w
`docs/GAME-BUILDER-SCALENIE.md`): z pierwszego — moduły
`core/` + `feature/`, schematy JSON, haptykę, normalizację PL TTS,
szablon narracyjny; z tego — bazę wiedzy narracyjnej jako szablon
i walidatory, tor llama.cpp/KleidiAI CPU, Oboe, DataStore+Tink,
walidator GGUF, bramkę Play AI policy i AI packs. Z żadnego nie
bierzemy jako warunku startu: UE/farmy GPU, płatnych API,
Audio2Face na GPU companion.

## 1. Założenia dokumentu

- Aplikacja Android, **API 36 / Android 16** wymagane od
  31 sierpnia 2026 r. (twierdzenie dokumentu); warstwa natywna C++
  z wyrównaniem stron pamięci **16 KB** w aktualizacjach Google Play
  od 1 lutego 2027 r. (NDK r28+, AGP 8.5.1+).
- **Model hybrydowy on-device + companion/cloud**: telefon ARM64 robi
  lokalnie orkiestrację agentów, scenariusze nieliniowe, edycję grafów
  decyzji, podgląd audio (Google Oboe) i proste projekty 2D/3D
  (llama.cpp z Arm KleidiAI, Google LiteRT-LM); ciężkie obliczenia
  AAA (Audio2Face-3D v3.0, wypalanie oświetlenia UE5) delegowane
  pakietami eksportowymi (OpenUSD, glTF 2.0 ORM, Interchange) do
  stacji roboczej / chmury.
- Nazwa „Quantum Dreams" z zapytania odnosi się do studia
  **Quantic Dream** (*Fahrenheit/Indigo Prophecy*, *Heavy Rain*,
  *Beyond: Two Souls*, *Detroit: Become Human*, *Star Wars Eclipse*;
  przejęcie przez NetEase za ok. 100 mln euro wg Insider Gaming —
  twierdzenie dokumentu). Baza wiedzy agentów odwzorowuje
  udokumentowane specyfikacje tego studia.

## 2. Specyfikacja Quantic Dream jako baza wiedzy agentów

Katalog `knowledge-base/quantic-dream/` (JSON Schema + prompt
systemowy). Wewnętrzna dokumentacja silnika QD nie jest jawna poza
GDC, blogiem #HotTech i wywiadami; budżety pamięci to starszy punkt
odniesienia (Creative Bloq, era PS3), konfigurowalne cele referencyjne,
nie współczesne limity AAA.

| Obszar | Specyfikacja QD (wg dokumentu) | Implementacja w Studio PRO |
|---|---|---|
| Scenariusz i rozgałęzienia | *Detroit* ok. 2 000 stron; rozdział finałowy *Battle for Detroit* 61 wyników/zakończeń; przejście 8–10 h | `:feature:flowchart-editor`: DAG ze zmiennymi stanu, „niewidoczne" wybory (*Beyond*), audyt ślepych uliczek (Narrative Agent) |
| Performance capture | Studio mocap 64 kamery optyczne, głos+mimika+ruch jednocześnie | Manifest sceny `scene_perf_manifest.json`: audio + krzywe **ARKit 52 blendshapes** |
| Wirtualna kamera (PopCorn) | Narzędzie PopCorn: kamera wirtualna + sekwencer wideo | `:feature:popcorn-camera`: oś czasu, lista ujęć (plan, zbliżenie, kąt, głębia ostrości), eksport do UE5 Sequencer / OpenUSD |
| Rendering i VRAM | PBR, wyłącznie jednostki fotometryczne (GDC 2018), Cluster Forward Rendering z AA; historycznie ok. 25 MB tekstur na postać, 100–150 MB VRAM na scenę | `pbr_budgets.json`: ORM w glTF 2.0 (R=AO, G=Roughness, B=Metallic), profil historyczny obok skalowalnych budżetów |
| Interakcja i QTE | Od złożonych sekwencji *Heavy Rain* do jednoprzyciskowych/wychyleniowych *Beyond* | Tryby Kino / Uproszczony / Taktyczny QTE, konfigurowalne okno czasowe, ścieżka porażki bez twardego stopu fabuły (fail-forward) |
| Lokalizacja i dubbing | Pełne audio + UI w głównych językach, UI w mniejszych; akcent i kontekst | `localization_matrix.csv`: pełny dubbing (audio + lip-sync) vs napisy UI, dopasowanie czasu do ust |

## 3. Architektura wieloagentowa i hybrydowy potok

Agenci komunikują się kontraktami wzorowanymi na MCP; każdy ma budżet
kontekstu (na mobile zalecane `n_ctx` < 2048 tokenów ze względu na
KV cache), dostęp do bazy wiedzy QD i politykę routingu: lekkie
operacje telefon, GPU desktopowe / narzędzia licencjonowane kolejka
**Companion Bridge / Cloud Worker**.

| Agent | Zakres | Wykonanie | Artefakty |
|---|---|---|---|
| 1. Narrative & Flowchart | Scenariusze, DAG, luki fabularne, dialogi z warunkami stanu | Lokalnie: llama.cpp (KleidiAI, GGUF Q4_0) lub LiteRT-LM (1–4B przy 6–8 GB RAM, 7–8B przy 12–16 GB) | `script_master.json`, `flowchart.dag`, `localization_matrix.csv` |
| 2. PopCorn Camera & Cutscene | Kadry, kamera wirtualna, tempo cięć, ogniskowe, QTE | Lokalnie (JSON/USD) + companion (UE Sequencer) | `cutscene_timeline.json`, `camera_rig.usda` |
| 3. Dubbing & Lip-Sync | Wskazówki aktorskie, głosy syntetyczne, usta i emocje | Hybrydowo: TTS prototyp; **Audio2Face-3D v3.0** (ONNX 725 MB, 180 mln param., GPU NVIDIA Ampere/Ada/Blackwell ≥4,4 GiB VRAM) offline/serwerowo → ARKit 52 | `vo_*.wav`, `facial_arkit52.json`, `emotion_curve.json` |
| 4. SFX & Audio Middleware | Foley, muzyka adaptacyjna, audio 3D, miks niskolatencyjny | Lokalnie: **Google Oboe** (AAudio/OpenSL ES); eksport banków FMOD/Wwise/MetaSounds | `sfx_cue_sheet.json`, `audio_bank_manifest.xml`, presety DSP |
| 5. Technical Art & Interchange | Siatki, ORM glTF 2.0, budżet VRAM (25 / 100–150 MB ref.), oświetlenie fotometryczne | Lokalnie: walidacja; desktop: UE5 Interchange (metry +Y-up → centymetry +Z-up) | `*.glb`, `*.usda`, `IEBP_GBS_Pipeline.uasset` |
| 6. QA & Play Policy Guard | Regresja grafu wyborów, Google Play AI-Generated Content Policy (filtry, deepfake/NSFW, logowanie) | Lokalnie + chmurowy klasyfikator przed publikacją | `qa_flowchart_report.json`, `ai_safety_audit_log.json` |

Ograniczenia sprzętowe z dokumentu:

- **LiteRT/LiteRT-LM NPU**: dwie biblioteki `libLiteRtDispatch_*.so`
  (Qualcomm QNN HTP / Google Tensor TPU) w jednym APK kolidują —
  LiteRT ładuje pierwszą bez sprawdzenia SoC. Rozwiązanie:
  device-targeting w Google Play albo przekierowanie katalogu
  (symlink) wg `Build.SOC_MANUFACTURER`.
- **llama.cpp Vulkan na Androidzie**: relacje społecznościowe
  (Termux, Snapdragon 7+ Gen 3 / Adreno 732) — niestabilność,
  `DeviceLostError`, OOM. Domyślny tor stabilny ARM64: **CPU +
  KleidiAI**; NPU/Vulkan warunkowo po teście urządzenia.

## 4. Struktura folderów i plików (Gradle Kotlin DSL)

Modułowa, feature-based; natywny C++ (NDK r28+), **DataStore + Tink**
zamiast wycofanego EncryptedSharedPreferences, Play for On-device AI,
baza wiedzy QD, szablony eksportowe.

```
GameBuilderStudioPRO/
├── settings.gradle.kts, build.gradle.kts, gradle.properties
├── gradle/libs.versions.toml        # AGP 8.5.1+, API 36, NDK r28+, datastore-tink 1.3.0
├── build-logic/convention/          # pluginy: Application, Library, Compose,
│                                    # Native16KbAlignment (zipalign -P 16, ELF 2^14),
│                                    # PlayAssetPack
├── app/                             # bazowy AAB ≤200–500 MB
│   └── src/main/
│       ├── AndroidManifest.xml      # foregroundServiceType, API 36 edge-to-edge
│       ├── kotlin/com/gbspro/studio/
│       │   ├── GameBuilderApp.kt    # WorkManager, DI (Hilt/Koin), detekcja SoC
│       │   ├── MainActivity.kt, navigation/StudioNavHost.kt
│       │   └── di/ (AppModule, AgentOrchestratorModule)
│       └── res/                     # strings z etykietą AI, data_extraction_rules,
│                                    # device_targeting_config (QNN/Tensor)
├── core/
│   ├── core-common/                 # GameProject, ProjectTier
│   │                                # (SIMPLE_INDIE/AA_NARRATIVE/AAA_CINEMATIC),
│   │                                # RuntimePageSize (sysconf), SocDetector
│   ├── core-datastore-tink/         # datastore-tink 1.3.0, proto, TinkKeysetManager
│   │                                # (Keystore + StreamingAead), migrator legacy
│   ├── core-database/               # Room + FTS (scenariusze 2 000+ stron):
│   │                                # SceneNode, DialogueLine, AssetMetadata,
│   │                                # AudioCue, AiIncidentLog, NarrativeGraphDao
│   ├── core-ai-runtime/             # InferenceRouter (KleidiAI/QNN/TPU/Cloud),
│   │                                # LlamaCppEngine (JNI GGUF mmap, KV),
│   │                                # LiteRtLmEngine, GgufSecurityValidator
│   │                                # (Jinja2 + SHA-256), NpuLibrarySymlinkFix,
│   │                                # CompanionBridgeClient (HTTP/gRPC)
│   ├── core-mcp/                    # McpToolRegistry, McpAgentBus, 6 agentów
│   ├── core-asset-delivery/         # AiPackManager (≤1,5 GB / łącznie 4 GB),
│   │                                # ModelDownloadWorker (WorkManager/UIDT),
│   │                                # MediaProcessingWorker (onTimeout + stopSelf)
│   └── core-policy/                 # PromptSafetyFilter, OutputModerationClassifier,
│                                    # AiDisclosureBadge, InAppReportContentDialog
├── native/                          # C++ NDK r28+, 16 KB
│   ├── llama_bridge/                # llama_jni.cpp (KleidiAI ON, native OFF),
│   │                                # dense_slab_allocator.h (madvise MADV_DONTNEED),
│   │                                # third_party/llama.cpp (submoduł ggml-org)
│   ├── audio_engine/                # Oboe: oboe_engine, oboe_jni, sfx_mixer_bus,
│   │                                # third_party/oboe (submoduł google/oboe)
│   └── gltf_validator/              # orm_channel_packer, vram_budget_checker
├── feature/                         # Compose Material 3
│   ├── feature-project-hub/         # kreator (2D/3D / AA / AAA) + silnik
│   ├── feature-agent-studio/        # konsola wieloagentowa, status MCP
│   ├── feature-flowchart-editor/    # graf rozgałęzień (styl Detroit)
│   ├── feature-popcorn-camera/      # oś czasu cutscenek, kamera wirtualna
│   ├── feature-dubbing-lipsync/     # dubbing, tłumaczenia, ARKit-52
│   ├── feature-sfx-audio/           # bank SFX, podgląd Oboe, FMOD/Wwise
│   ├── feature-scene-viewport/      # lekki podgląd glTF 2.0 / PBR
│   ├── feature-exporter/            # paczki UE5/Unity/Godot + raport licencji
│   └── feature-policy-safety/       # audyt, zgłaszanie, dostęp reviewerów
├── ai-packs/                        # Play for On-device AI (tylko modele, bez .so)
│   ├── pack-llm-narrative-q4/       # ≤1,5 GB (Q4_0 GGUF KleidiAI)
│   └── pack-litert-qualcomm-qnn/    # AOT dla Snapdragon HTP
├── knowledge-base/quantic-dream/
│   ├── quantic_dream_master_spec.json
│   ├── branching_flowchart_rules.json   # DAG, niewidoczne wybory, 61 wyników ref.
│   ├── qte_design_matrix.json           # Heavy Rain vs Beyond
│   ├── popcorn_camera_grammar.json
│   ├── pbr_lighting_and_vram_budgets.json  # fotometria, Cluster Forward, 25/100–150 MB
│   ├── dubbing_localization_spec.json
│   └── mocap_arkit52_mapping.json        # 64 kamery → ARKit 52
├── pipeline-templates/
│   ├── unreal-engine-5/             # Interchange (IEBP_GBS_GLTFPipeline,
│   │                                # usd_import_settings), Audio2Face bridge
│   ├── godot-android/               # export_preset_template.cfg
│   ├── unity/                       # gltf_orm_importer_preset.json
│   └── audio-middleware/            # fmod (darmowy <$200k rev / <$600k budżet),
│                                    # wwise (indie <$250k budżet), metasounds ($0 UE5)
└── tools/ci/
    ├── check_16kb_elf_alignment.sh  # readelf -l + zipalign -c -P 16 -v 4
    ├── check_google_play_ai_audit.py  # 100–1 000 promptów brzegowych
    └── validate_qd_knowledge_base.py
```

## 5. Konfiguracje referencyjne

### `app/build.gradle.kts` (API 36, NDK r28+, Tink, ABI)

Tylko `arm64-v8a` (zakres 16 KB, KleidiAI); `datastore-tink:1.3.0`
(wg dokumentu 21 października 2026 r.); pakiety AI jako asset packs.
Wersje do weryfikacji czystym buildem — patrz scalenie (sprzeczność
AGP 8.5.1+ tutaj vs 9.0.0/9.2.1 w innych dokumentach).

```kotlin
plugins {
    id("com.android.application") // AGP 8.5.1+ dla 16 KB zip-align
    id("org.jetbrains.kotlin.android")
}
android {
    namespace = "com.gbspro.studio"
    compileSdk = 36
    ndkVersion = "28.0.13004108" // NDK r28+: wyrównanie ELF 2**14
    defaultConfig {
        applicationId = "com.gbspro.studio"
        minSdk = 28
        targetSdk = 36 // wymóg Play od 31.08.2026 wg dokumentu
        versionCode = 1
        versionName = "1.0.0-pro"
        ndk { abiFilters += listOf("arm64-v8a") }
    }
    assetPacks += listOf(
        ":ai-packs:pack-llm-narrative-q4",
        ":ai-packs:pack-litert-qualcomm-qnn"
    )
}
dependencies {
    implementation("androidx.datastore:datastore:1.3.0")
    implementation("androidx.datastore:datastore-tink:1.3.0")
    implementation("androidx.work:work-runtime-ktx:2.10.0")
}
```

### `native/CMakeLists.txt` (llama.cpp KleidiAI + Oboe)

Flagi wymagane przy cross-compile NDK: `GGML_NATIVE=OFF`,
`GGML_OPENMP=OFF`, `GGML_LLAMAFILE=OFF`, `LLAMA_OPENSSL=OFF`;
`GGML_CPU_KLEIDIAI=ON` — mikrojądra Arm z detekcją CPU w runtime.

```cmake
cmake_minimum_required(VERSION 3.22)
project(gbspro_native LANGUAGES C CXX)
set(GGML_CPU_KLEIDIAI ON CACHE BOOL "" FORCE)
set(GGML_NATIVE OFF CACHE BOOL "" FORCE)
set(GGML_OPENMP OFF CACHE BOOL "" FORCE)
set(GGML_LLAMAFILE OFF CACHE BOOL "" FORCE)
set(LLAMA_OPENSSL OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_COMMON OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(LLAMA_BUILD_SERVER OFF CACHE BOOL "" FORCE)
add_subdirectory(llama_bridge/third_party/llama.cpp build-llama)
add_subdirectory(audio_engine/third_party/oboe build-oboe)
add_library(gbspro_llama_jni SHARED llama_bridge/llama_jni.cpp)
target_link_libraries(gbspro_llama_jni llama ggml android log)
add_library(gbspro_oboe_jni SHARED
    audio_engine/oboe_engine.cpp audio_engine/oboe_jni.cpp)
target_link_libraries(gbspro_oboe_jni oboe android log)
```

Alokatory własne: nigdy `PAGE_SIZE = 4096` na sztywno —
`sysconf(_SC_PAGESIZE)`, dense-first, `madvise(MADV_DONTNEED)` dla
dużych buforów >64 KB.

### `knowledge-base/quantic-dream/quantic_dream_master_spec.json`

Ładowany do kontekstu agentów MCP przy projektach AA_NARRATIVE /
AAA_CINEMATIC. Liczby to referencje historyczne dokumentu.

```json
{
  "studio_reference": "Quantic Dream (Potocznie: Quantum Dreams)",
  "reference_titles": ["Heavy Rain", "Beyond: Two Souls",
    "Detroit: Become Human"],
  "narrative_architecture": {
    "target_script_pages_aaa": 2000,
    "single_playthrough_hours": [8, 10],
    "max_outcomes_finale_chapter_ref": 61,
    "graph_type": "DAG_with_persistent_state_variables",
    "choice_visibility_modes": ["explicit_flowchart_tree",
      "invisible_organic_choices"]
  },
  "performance_and_camera": {
    "mocap_optical_cameras_ref": 64,
    "simultaneous_capture": ["voice", "facial", "body"],
    "virtual_camera_tool_pattern":
      "PopCorn (Virtual Camera + Video Sequencer)",
    "facial_export_standard": "ARKit_52_Blendshapes"
  },
  "rendering_and_memory_budgets": {
    "shading_model": "PBR_Metallic_Roughness_ORM",
    "lighting_units": "strictly_photometric",
    "pipeline_reference": "Cluster_Forward_Rendering_with_AA",
    "historical_baseline_note": "Creative Bloq PS3-era reference",
    "hero_character_texture_budget_mb": 25,
    "environment_set_vram_budget_mb": [100, 150]
  },
  "interaction_qte": {
    "modes": ["heavy_rain_complex_motion",
      "beyond_streamlined_single_input"],
    "require_fail_forward_branch": true
  },
  "localization_dubbing": {
    "tier_1_languages": ["full_audio_dub", "lip_sync_retarget", "ui"],
    "tier_2_languages": ["ui_and_subtitles_only"],
    "preserve_character_accents_and_dialects": true
  }
}
```

## 6. Skalowanie: prosta gra → AAA

| Parametr | Profil 1: Indie | Profil 2: AA narracyjna | Profil 3: AAA kinowa |
|---|---|---|---|
| Silnik i opłaty | Godot Android lub Unity Personal (darmowy <200 tys. USD) | Unity Pro (per stanowisko) lub UE5 (darmowy do 1 mln USD brutto) | UE5 (5% tantiem >1 mln USD; Epic Games Store bez tantiem) |
| Audio/SFX | Oboe lub MetaSounds ($0) | FMOD (darmowy <200 tys. USD rev / 600 tys. USD budżetu; Indie 2 tys., Basic 6 tys. USD) | Wwise (indie <250 tys. USD budżetu; szacunki AAA 50–200 tys. USD+) |
| Dubbing/lip-sync | Tekst/napisy + próbki z telefonu | TTS + fonemy/emocje → blendshapes | Audio2Face-3D (SDK MIT, wagi Open Model License) na GPU companion ≥4,4 GiB → ARKit 52 |
| Format 3D/cutscenki | Sceny Godot / lekkie .glb | glTF 2.0 ORM + ścieżki PopCorn | OpenUSD + UE5 Interchange (LOD/Nanite, Blueprint Pipeline) |
| Scenariusz | Liniowy/dialog 5–30 węzłów | DAG 50–300 stron, 3–10 zakończeń | Pełny graf wieloaktowy (ref. 2 000 stron, dziesiątki wariantów finału) |

Próg Unity vs UE5 wg kalkulatora The Slide Factory (twierdzenie
dokumentu): 3 stanowiska × 2 lata Unity Pro = 13 860 USD; UE5 droższy
dopiero powyżej 1 277 200 USD brutto (przy 2 mln USD tantiema
50 000 USD). Kreator pokazuje porównanie przed eksportem.

## 7. Zgodność Google Play (2026–2027) i bezpieczeństwo

- **API 36** od 31 sierpnia 2026 r. (nowe aplikacje i aktualizacje);
  edge-to-edge (Material 3 Scaffold).
- **16 KB page size** od 1 lutego 2027 r. dla aplikacji celujących
  w API 35+; CI: wyrównanie LOAD do 2^14 i `zipalign -c -P 16 -v 4`.
- **Play Asset Delivery / AI packs**: pakiet ≤1,5 GB po kompresji,
  łącznie ≤4 GB; moduł bazowy ≤500 MB (Unity: 200 MB przy dzieleniu
  binariów); AI packs **bez kodu i .so** — tylko wagi modeli.
- **ForegroundService Android 15+**: dataSync + mediaProcessing
  wspólny limit 6 h / 24 h; pobieranie modeli i pakowanie przez
  WorkManager / UIDT, `onTimeout()` → `stopSelf()`.
- **EncryptedSharedPreferences wycofane** (kwiecień 2025,
  1.1.0-alpha07) → DataStore + Tink 1.3.0, Keystore.
- **Play AI-Generated Content Policy**: oznaczenie w sklepie i UI
  („Content generated or assisted by AI"), filtry wejścia/wyjścia
  (deepfake, treści intymne bez zgody), przycisk zgłaszania
  w aplikacji, logi audytu 100–1 000 promptów, konta testowe
  reviewerów bez paywalla.
- **Bezpieczeństwo GGUF**: szablony Jinja2 w pliku = ryzyko wykonania
  kodu; `GgufSecurityValidator` weryfikuje SHA-256 i ładuje tylko
  z zaufanych AI packs / zweryfikowanego rejestru.
