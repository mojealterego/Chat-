# Zunifikowana Architektura OMEGA-X Mobile Studio

Dokument projektowy przesłany przez Andrzeja 2026-12-30, rozpisany
strukturalnie. Liczby, daty wydań i przyspieszenia podane w dokumencie
są twierdzeniami dokumentu (część pochodzi z symulacji warstw
wirtualnych, nie z pomiarów na fizycznym sprzęcie) — patrz analiza
scalenia w `docs/GAME-BUILDER-SCALENIE.md`.

## Idea

Synteza trzech wcześniejszych filarów ekosystemu OMEGA-X w jedną
platformę **OMEGA-X Mobile Studio**: natywną aplikację do tworzenia,
symulowania, kompilowania i eksportowania gier bezpośrednio na
Androidzie 17 (API 37), zgodną z wymogami Google Play 2026–2027
(16 KB page size od 1 lutego 2027 r., API 37 od sierpnia 2027 r.),
optymalizowaną pod flagowe SoC (Snapdragon 8 Elite Gen 5,
MediaTek Dimensity 9500 z ARM SME2):

1. **Filar I — Chimera-X3D**: wirtualna mikroarchitektura hybrydowa
   (synteza AMD Ryzen 7 9850X3D i Intel Core Ultra 9 285K):
   4-poziomowa hierarchia cache, prefetcher Delta-Stride/Markowa,
   magistrala Zero-Hop, planista SCX_OMEGA_LAVD_HYBRID.
2. **Filar II — silnik wnioskowania C++23**: HiRadix Tree,
   TurboQuant 3-bit, XGrammar-2, OMEGA-GGUF v3, Winograd.
3. **Filar III — substrat bezmnożeniowy i sensoryczny**:
   T-MAC/BitNet TQ2_0, MADDNESS, DejaVu/PowerInfer, przechwytywanie
   ABI CUDA, bufor SPSC Zero-Copy.

Zasada dokumentu: rozdzielić ograniczenia fizycznego krzemu mobilnego
(84,8 GB/s LPDDR5X-5300, budżet termiczny 4,9–8,0 W, brak 128 MB
3D V-Cache i 96 GB GDDR7) od zysków algorytmicznych — eliminacja
nadmiarowości: LUT na ARM NEON/SME2, 85% rzadkości MLP, 3-bitowa
kompresja KV (teoretycznie 5,33× mniejszy ruch niż FP16), 4–8×
mniejszy VRAM przez KTX2/ASTC, AHardwareBuffer + SPSC, opcjonalne
odciążenie na zdalną stację RTX PRO 6000 Blackwell.

Stos: AGP 9.0.0, Gradle 9.1.0, NDK r28+/r29, compileSdk 37,
Vulkan 1.4.

## 1. Macierz syntezy filarów

| Filar | Rdzeń | Bariera mobilna | Adaptacja |
|---|---|---|---|
| I Chimera-X3D | Cache 4-poziomowa, prefetcher, Zero-Hop, SCX_OMEGA_LAVD_HYBRID (EHFI+LAVD+Warmth) | Brak eBPF sched_ext bez roota, brak 3D V-Cache, dławienie termiczne | LAVD+Warmth w userspace nad ADPF (APerformanceHint, AThermal), wątki gry na rdzeniach Prime/Perf, kompilacja/I/O na rdzeniach tła, cache pod 8 MB SLC i 18 MB HPM |
| II Silnik C++23 | OMEGA-GGUF v3 (mmap, 64 B), HiRadix Tree L1/L2/L3, TurboQuant (QJL4+MSE2, śr. 3 bity/KV), XGrammar-2 PDA + Jump-Forward, Winograd F(4×4,3×3), OMEGA-Sim DES+Roofline | Limity RAM Androida 17, brak Blackwell TMEM, flash bez UFS 4.1 | mmap wyrównany do 16 KB, HiRadix dla kontekstu projektu/API, XGrammar-2 wymusza schematy JSON scen/skryptów, Winograd NEON; TMEM tylko w module Remote Workstation |
| III Substrat | Przechwytywanie ABI CUDA (CFG 4 trybów FP), T-MAC/BitNet.cpp (TQ2_0, TL1 NEON vqtbl1q_s8), MADDNESS PQ, DejaVu+PowerInfer (85% rzadkości MLP), LockFreeSPSCRingBuffer alignas(64) | Brak CUDA na Androidzie, budżet baterii, opóźnienia wejścia | Wirtualna warstwa PTX→Vulkan 1.4 Compute/SPIR-V, LiteRT+QNN zamiast NNAPI, TL1 NEON+SME2, SPSC Zero-Copy dla dotyku/IMU/edytora |
| IV Android Game Engine & Editor (nowy) | Edytor 2D/3D, Vulkan 1.4, KTX2/ASTC, libshaderc, AHardwareBuffer, Perfetto | Fragmentacja GPU (Adreno/Mali/Xclipse), kompilacja shaderów, blokady Play 2027 | Adaptive-First Android 17 (App Bubbles, Desktop PiP, Continue On), Host Image Copy, 64-bajtowa geometria wavefront, On-Device AAB/APK Builder |

Przyspieszenia z symulacji stacjonarnych (2,63× / 3,94×) pochodzą
z modeli warstw wirtualnych. Weryfikacja mobilna: Perfetto
(gpu.renderstages, gpu.counters, vulkan.memory_tracker) + OMEGA-Sim
skalibrowany pod 84,8 GB/s i budżet termiczny.

## 2. Ulepszenia 2026–2027

### 2.1. 16 KB page size i alokatory Dense-First

Termin Play: 1 lutego 2027 r. dla aplikacji targetujących API 35+.
NDK r28+/r29 domyślnie wyrównuje segmenty ELF do 16 KB. Zasady:
dynamiczne `sysconf(_SC_PAGESIZE)` zamiast stałego 4096; dense-first
(alokacja z najbardziej zapełnionych stron slabu); wyrównanie pul
PagedAttention/aren/geometrii do wielokrotności strony przy 64 B
linii cache; `madvise(MADV_DONTNEED/MADV_FREE)` dla buforów >64 KB.

### 2.2. Adaptive-First Android 17 (API 37)

Aplikacja narzędziowa podlega pełnym regułom adaptacyjnym (gry są
zwolnione z przymusowej skalowalności >600 dp, edytor nie).
Swobodne okienkowanie, App Bubbles, Bubble Bar, Desktop Interactive
PiP — edytor i Play-in-Editor jako dwa interaktywne panele.
Brak restartu Activity przy zmianach klawiatury/nawigacji/dotyku/
koloru. Continue On (handoff telefon↔tablet), podpisywanie PQC.

### 2.3. Vulkan 1.4, wavefront, KTX2/ASTC

Host Image Copy (VK_EXT_host_image_copy, obowiązkowy Android 16+)
dla UMA bez kolejki transferowej; dynamiczne offsety UBO, niemutowalne
samplery, liniowe pule deskryptorów. Tekstury KTX2+Basis Universal
(ETC1S, UASTC LDR 4×4/HDR 6×6i) — 4–8× mniej VRAM niż RGBA.
64-bajtowe rekordy TriangleShadeGPU/ShadeMaterialGPU (2 materiały na
linię 128 B; w projekcie Pathways −69,2% pasma), inline
VK_KHR_ray_query, vkCmdDispatchIndirect, Mesh Shading (Adreno 840,
Mali-G1 Ultra). Shadery: libshaderc_combined GLSL→SPIR-V; fallback
OpenGL ES 3.2 (wzorzec gl_compatibility z Godota). Optymalizacje
The Forge/Google w Godocie 4: −10–20% czasu klatki w testach
dokumentu.

### 2.4. AI na urządzeniu: LiteRT, QNN, SME2, T-MAC

NNAPI przestarzały od Androida 15. Trzy warstwy: (1) LiteRT
CompiledModel, Accelerator.NPU/GPU, qnn-litert-delegate dla Hexagon
i ścieżki MediaTek/Tensor/Samsung; (2) natywna ścieżka C++23:
T-MAC TL1 + BitNet TQ2_0 (modele trójwartościowe 1,58-bit) na NEON
vqtbl1q_s8 i ARM SME2, DejaVu/PowerInfer 85% rzadkości MLP,
TurboQuant 3-bit KV; (3) XGrammar-2 PDA + Jump-Forward — walidacja
każdego wyjścia agenta modyfikującego scenę/graf shaderów/manifest.

### 2.5. ADPF + wirtualny planista LAVD

Wątki natywne (Vulkan, fizyka, audio, AI, shaderc, eksport) pod
adpf_lavd_scheduler: dlsym z libandroid.so (APerformanceHint_*,
AWorkDuration API 35+, AThermal_getThermalHeadroomThresholds).
Przy progu umiarkowanego dławienia: kompilacja shaderów i KTX2
w APERF_HINT_POWER_EFFICIENCY, niższa rozdzielczość dynamiczna /
mniej próbek ray query, mniejszy budżet tokenów — przed agresywnym
zrzuceniem taktowań.

### 2.6. Opcjonalny węzeł zdalny Blackwell

Klient RPC do stacji RTX PRO 6000 Blackwell (96 GB GDDR7 ECC,
1792 GB/s, MIG 4×24 GB, 600 W) dla wypiekania GI, treningu shaderów
neuronowych i modeli 70B+; ten sam silnik C++23 ze ścieżką
TMEM+NVFP4.

## 3. Struktura projektu omega-x-android-studio/

Monorepo Gradle/CMake: Kotlin/Compose UI, rdzeń C++23 NDK r28+/r29,
budowanie APK/AAB na urządzeniu, weryfikacja i profilowanie.

### 3.1. Konfiguracja budowania

- `settings.gradle.kts` — moduły :app, :core-native, :engine-vulkan,
  :ai-runtime, :asset-pipeline, :ondevice-builder, :editor-ui,
  :telemetry-perfetto, :remote-blackwell.
- `build.gradle.kts` — AGP 9.0.0, Gradle 9.1.0, compileSdk 37,
  Configuration Cache.
- `gradle/libs.versions.toml` — NDK 28.x/29.x, CMake 3.28+, Compose,
  LiteRT, qnn-litert-delegate, coroutines.
- `config/omega_mobile_profile.json` — profile SoC, progi termiczne
  ADPF, budżety RAM, limity HPM/SLC.
- `Omegafile.spec` — manifest modelu lokalnego (quant_policy
  TurboQuant, gramatyki XGrammar-2, strona 16 KB).
- `ci/verify_16kb_alignment.py` — audyt .so w APK/AAB (LOAD 2^14).

### 3.2. :app i :editor-ui

- `app/build.gradle.kts` — targetSdk 37, minSdk 29 (33+/35+ zalecane),
  arm64-v8a + x86_64, PQC signing.
- `AndroidManifest.xml` — GameActivity/EditorActivity, App Bubbles,
  recreateOnConfigChanges.
- `OmegaStudioApp.kt` — pule AHardwareBuffer, ProfilingManager, JNI.
- `MainEditorActivity.kt` — split-view edytor+viewport, Continue On,
  Desktop PiP, klawiatura/mysz BT.
- `TouchViewportOverlay.kt` — gesty, gizmo 3D, zdarzenia do SPSC.
- `SceneHierarchyPanel.kt` — inspektor ECS, VRAM, rekordy 64 B.
- `NodeGraphShaderEditor.kt` — graf shaderów, libshaderc w tle.
- `AiCopilotPanel.kt` — asystent AI, XGrammar-2, LiteRT/T-MAC.
- `ThermalTelemetryHud.kt` — klatka, 1% low, headroom, pamięć 16 KB.

### 3.3. :core-native (C++23)

- `CMakeLists.txt` — C++23 -O3, detekcja NEON/i8mm/SME2,
  -Wl,-z,max-page-size=16384.
- `platform/page_aware_allocator.hpp` — Dense-First, sysconf,
  slaby 16 KB, linie 64 B, madvise >64 KB.
- `platform/adpf_lavd_scheduler.hpp` — HybridOmegaScheduler
  (LAVD+Warmth+EHFI 0–4) nad ADPF.
- `substrate/sensory_gt_ring.hpp` — LockFreeSPSCRingBuffer.
- `substrate/tmac_sme2_lut.hpp` — T-MAC/BitNet TQ2_0 TL1 NEON,
  MADDNESS PQ, SME2.
- `substrate/sparsity_engine.hpp` — DejaVu+PowerInfer 85% MLP.
- `inference/omega_gguf_mmap.hpp` — OMEGA-GGUF v3 mmap, memfd.
- `inference/hi_radix_paged_cache.hpp` — HiRadix L1/L2/L3,
  PagedAttention, budżet tokenów.
- `inference/turboquant_mobile.hpp` — QJL4+Hadamard/MSE2, NEON/Vulkan.
- `inference/xgrammar2_fsm.hpp` — PersistentPDAStack, Jump-Forward.
- `edge/winograd_arm_neon.hpp` — Winograd F(4×4,3×3) NEON.
- `bridge/cuda_ptx_to_vulkan.hpp` — PTX CFG → Vulkan SPIR-V.
- `jni_bridge_zero_copy.cpp` — RegisterNatives, AHardwareBuffer.
- `omega_mobile_appliance.cpp` — orkiestrator rdzenia.

### 3.4. :engine-vulkan, :asset-pipeline, :ai-runtime

- `vulkan14_device.hpp` — Vulkan 1.4, Host Image Copy, ray query,
  cooperative matrix, Mesh Shading, fallback GLES 3.2.
- `descriptor_linear_pool.hpp` — liniowe pule, dynamiczne UBO.
- `wavefront_geometry_64b.hpp` — rekordy 64 B, dispatch indirect.
- `runtime_shaderc_service.hpp` — GLSL→SPIR-V, cache UFS.
- Shadery: `wavefront_intersect.comp`, `turboquant_kv_decode.comp`,
  `pbr_uber_mobile.frag` (TBDR, 18 MB HPM).
- `ktx2_basisu_loader.hpp` — KTX2/Basis → ASTC/ETC2, Host Image Copy.
- `gltf_meshopt_importer.cpp` — glTF/GLB, meshlety, BLAS/TLAS.
- `LiteRtNpuRouter.kt` — LiteRT NPU/GPU, fallback T-MAC/SME2.

### 3.5. Eksport, telemetria, węzeł zdalny, testy

- `FastApkPackager.kt` — testowy APK bez Gradle z telefonu
  (analogia Godot 4.4+).
- `BackgroundAabWorker.kt` — AAB przez Gradle w tle, limity RAM,
  PQC signing.
- `perfetto_gpu_bridge.cpp` — ślady Perfetto GPU/pamięci/mocy.
- `omega_mobile_des_sim.py` — OMEGA-Sim: 84,8 GB/s, 18 MB HPM,
  8 MB SLC, koperta 5–8 W.
- `blackwell_rpc_client.hpp` — gRPC/QUIC do RTX PRO 6000.
- `test_omega_mobile_suite.cpp` — zgodność bitowa T-MAC LUT,
  MADDNESS PQ, rzadkość DejaVu, Dense-First 16 KB, SPSC.

## 4. Kontrakt parametrów budowania

| Parametr | Wartość |
|---|---|
| AGP / Gradle | 9.0.0 / 9.1.0 |
| SDK min/compile/target | 29 / 37 / 37 (33+ zalecane) |
| NDK | r28+/r29, c++_shared spójny z libshaderc |
| Język rdzenia | C++23 (-O3 -fno-math-errno) |
| Linker ELF | -Wl,-z,max-page-size=16384 |
| ABI | arm64-v8a, x86_64 |
| Grafika | Vulkan 1.4 (Host Image Copy, fallback GLES 3.2), KTX2/ASTC |
| AI | LiteRT (qnn delegate) + T-MAC TL1/SME2, bez NNAPI |

## 5. Bramy walidacji i ryzyka

1. **16 KB** (przed 1.02.2027): verify_16kb_alignment.py + APK
   Analyzer na każdej .so, także zależności (qnn-runtime, libshaderc);
   testy na jądrze 16 KB.
2. **Termiczna / 1% low**: 30-min sesje Perfetto+ADPF na Snapdragon
   8 Elite Gen 5 i Dimensity 9500; cel 4,9–6,0 W, bez pików >20 W.
3. **Matematyka/ABI**: test_omega_mobile_suite — zerowy błąd LUT
   T-MAC vs GEMM, falsyfikacja znaku, MADDNESS PQ, 85% DejaVu, SPSC.
4. **Adaptacyjna Android 17** (przed sierpniem 2027): telefon,
   składany, tablet; App Bubbles, Desktop PiP, Continue On; brak
   utraty kontekstu Vulkan/HiRadix przy klawiaturze/myszy.

Ryzyko główne dokumentu: zmienność sterowników Vulkan i wsparcia
VK_KHR_cooperative_matrix / Mesh Shading / ray query między
Adreno/Mali-G1/średnią półką — zabezpieczenie: ścieżka awaryjna
Vulkan bez RT → GLES 3.2 i profil omega_mobile_profile.json.
