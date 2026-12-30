# Game Builder Studio PRO na Androida — dokument projektowy

Data zapisu: 2026-12-30. Źródło: dokument przesłany przez Andrzeja
„Projekt architektury i kompletnej struktury plików aplikacji Game
Builder Studio PRO na Androida". Zapisano strukturę, architekturę,
tabele i kod referencyjny.

> **Uwaga o zakresie tego zapisu.** Repozytorium Chat- jest publiczne.
> Wbudowany szablon narracyjny „Człowiek Roku" („Cieszyn Noir") ujęto
> tutaj wyłącznie strukturalnie: liczba aktów, rozdziałów i postaci,
> typy mechanik oraz moduły. Szczegółowe profile postaci, dane rodzinne
> i prawne oraz treść sprawy **nie zostały przepisane** do publicznego
> repozytorium. Pełna treść szablonu zostaje poza publicznym repo do
> decyzji Andrzeja (repo prywatne albo lokalny katalog).

## 1. Założenie produktu

Game Builder Studio PRO to hybrydowa platforma produkcyjna:

- natywna aplikacja Android: **Kotlin, Jetpack Compose, Google
  Filament, wbudowany Godot 4**;
- orkiestrator wieloagentowy AI w chmurze albo na stacji roboczej GPU;
- serwer **Model Context Protocol (MCP)** dla Unreal Engine 5.8.

Architektura rozdziela warstwę edycyjną i podglądową na telefonie od
ciężkiego renderowania, kompilacji shaderów, symulacji i generowania
zasobów AAA na zewnętrznych węzłach GPU. Jedna aplikacja ma prowadzić
od prostych gier 2D/3D uruchamianych lokalnie w Godot 4 do złożonych
dramatów interaktywnych klasy AAA w Unreal Engine 5.8, z polskim
dubbingiem, animacją twarzy (lip-sync), dźwiękiem binauralnym 3D
i haptyką.

Projektem weryfikacyjnym (*vertical slice*, wbudowany szablon AAA)
jest gra narracyjna **„Człowiek Roku"** (podgatunek „Cieszyn Noir",
paradygmat Quantic Dream): **4 akty, 70 rozdziałów, ponad 50 profili
postaci**, moduł post-game „Akt Oskarżenia" oraz 3-rozdziałowe DLC
„Bo to jest farsa". Treść szablonu — patrz uwaga na górze dokumentu.

## 2. Warstwa technologiczna i ograniczenia Androida (grudzień 2026)

Dwa twarde ograniczenia platformowe z dokumentu:

1. **16 KB rozmiar stron pamięci** dla aplikacji z kodem natywnym
   (.so); termin egzekwowania aktualizacji w Google Play według
   dokumentacji Android Developers: **1 lutego 2027 r.**
2. **6-godzinny limit** usług pierwszoplanowych (ForegroundService)
   typu `dataSync` i `mediaProcessing` w ciągu 24 h w Androidzie 15
   i 16 (otwarcie aplikacji resetuje licznik). Długie zadania
   (generowanie 3D, dubbing, paczkowanie UE 5.8) delegowane są do
   kolejki chmurowej i synchronizowane przez WorkManager albo zadania
   transferu inicjowane przez użytkownika.

| Warstwa | Technologia (stan IV kw. 2026 wg dokumentu) | Rola | Ograniczenia / uwagi |
|---|---|---|---|
| Budowanie Android | AGP 9.1/9.2 (API 37.0), Gradle 9.3.1/9.4.1, KGP 2.2.10/2.3.10 | Kompilacja modułowa, agregacja testów i pokrycia | Kompatybilność z wbudowanym Kotlinem w AGP 9.x; NDK r28+ dla wyrównania 16 KB ELF |
| UI | Jetpack Compose BOM 2026.11.01 (Compose 1.13, compileSdk 37.1, Kotlin 2.2+) | Edytor węzłów, inspektor sceny, mikser audio, oś czasu cutscenek | Od Compose 1.12 pełny potok Wide Color Gamut (Display P3) i HDR — podgląd gradacji „Cieszyn Noir" |
| Podgląd 3D | Google Filament 1.82.0 (`filament-android`, `gltfio-android`, `filament-utils-android`) | Lekki natywny render PBR glTF 2.0 w edytorze mobilnym | Brak kompilacji materiałów w locie w rdzeniu — prekompilacja offline `matc` (albo duży moduł `filamat`) |
| Silnik lokalny (Tier 1–2) | Godot 4 jako biblioteka Android (Gradle embedding) | Natychmiastowe uruchamianie i eksport prostych gier 2D/3D na telefonie | Weryfikacja zgodności bibliotek .so z 16 KB stronami |
| Silnik AAA (Tier 3–4) | Unreal Engine 5.8 (czerwiec 2026) — Vulkan Mobile Forward Renderer + ASTC | Gry filmowe i dramaty narracyjne na farmie GPU, eksport Android (ASTC) | Wbudowany MCP w UE 5.8 eksperymentalny; brak wstrzykiwania wejścia gracza w testach PIE |
| Wymiana scen i zasobów | OpenUSD v26.11.1 (październik/listopad 2026) | Kanoniczny format sceny, hierarchia LoD (`UsdLodRootAPI`), autorstwo zasobów (`usdauthors`) | Wspólny kontrakt: Blender, generatory 3D AI, UE 5.8 |
| Orkiestracja agentów | LangGraph (graf stanowy) + CrewAI (zespoły ról) + MCP | Pętle, punkty kontrolne, akceptacja człowieka (HITL) | AutoGen zarchiwizowany (wg źródeł branżowych kwiecień 2026) — nowe projekty na LangGraph/CrewAI/MAF |
| Haptyka | Android `VibrationEffect.Builder` (Android 16+ 26Q4), fallback `VibrationEffect.Composition` | Bicie serca, ataki paniki, sprzężenie QTE | Uprawnienie `VIBRATE`; sprawdzanie `arePrimitivesSupported` dla starszego API |
| Dźwięk / spatial audio | Wwise 2026.1 (Tempest 3D AudioTech), FMOD Studio, UE5 MetaSounds, Steam Audio | Dźwięk binauralny HRTF, pokoje/portale, dyfrakcja, RTPC | Dla prostych gier wystarczą natywne miksery; Wwise w złożonych scenach dialogowych |

Dokument powołuje się na analizę dostawcy chmury GPU (Spheron):
badanie z 2026 r., 6 259 wdrożonych agentów AI, średnia skuteczność
56,6% — nie jest to niezależny benchmark branży gier, ale wskazuje
ryzyko błędów w długich pętlach. Wniosek architektoniczny: agenci nie
jako jednorazowe wywołania LLM, lecz deterministyczne grafy stanowe
**LangGraph** z checkpointami, wznowieniem po błędzie i bramkami
zatwierdzania przed kosztownymi operacjami.

## 3. Kompletna struktura folderów i plików (monorepo)

```
GameBuilderStudioPRO/
├── README.md
├── .gitignore
├── .gitattributes            # Git LFS dla *.glb, *.usdz, *.wav, *.uasset, *.pak
├── settings.gradle.kts       # moduły Android + runtime Godot
├── build.gradle.kts          # root AGP 9.2 / Kotlin 2.3 / Compose Compiler
├── gradle.properties         # enableJetifier=false, pamięć Gradle
├── gradle/
│   └── libs.versions.toml    # katalog wersji (Compose BOM 2026.11.01, Filament 1.82.0)
├── build-logic/
│   └── convention/           # konwencje Gradle (16 KB NDK, Compose, Hilt)
│       ├── build.gradle.kts
│       └── src/main/kotlin/
│           ├── AndroidApplicationConventionPlugin.kt
│           ├── AndroidNative16KbConventionPlugin.kt
│           └── AndroidComposeConventionPlugin.kt
│
├── app/                      # główna aplikacja Android
│   ├── build.gradle.kts
│   ├── proguard-rules.pro
│   └── src/main/
│       ├── AndroidManifest.xml   # VIBRATE, POST_NOTIFICATIONS, FGS dataSync/mediaProcessing
│       ├── kotlin/com/gbstudiopro/app/
│       │   ├── StudioApplication.kt    # DI, WorkManager, kanały powiadomień
│       │   ├── MainActivity.kt         # edge-to-edge, Display P3/HDR, host Compose
│       │   ├── navigation/
│       │   │   ├── StudioNavHost.kt
│       │   │   └── StudioRoutes.kt
│       │   └── service/
│       │       ├── AssetSyncService.kt # ForegroundService dataSync + onTimeout()
│       │       └── AudioBakeWorker.kt  # WorkManager dla zadań > 6 h
│       └── res/
│           ├── values/themes.xml
│           ├── values-pl/strings.xml   # pełna lokalizacja polska UI
│           └── xml/network_security_config.xml
│
├── core/                     # wspólne moduły fundamentowe
│   ├── core-designsystem/    # tokeny UI „Cieszyn Noir" (biel, czerń, chorobliwa żółć), HDR/P3
│   │   └── src/main/kotlin/com/gbstudiopro/core/designsystem/
│   │       ├── theme/Color.kt
│   │       ├── theme/Theme.kt
│   │       └── components/NoirPanel.kt
│   ├── core-model/           # kontrakty domenowe (ProjectTier, Chapter, Character, QteEvent)
│   │   └── src/main/kotlin/com/gbstudiopro/core/model/
│   │       ├── GameProject.kt
│   │       ├── NarrativeGraph.kt
│   │       ├── CharacterProfile.kt
│   │       ├── AudioCue.kt
│   │       └── AgentJobState.kt
│   ├── core-network/         # klient REST/WebSocket/SSE do orkiestratora i MCP gateway
│   │   └── src/main/kotlin/com/gbstudiopro/core/network/
│   │       ├── OrchestratorApi.kt
│   │       ├── McpStreamClient.kt
│   │       └── AuthInterceptor.kt
│   ├── core-database/        # Room DB (projekty, checkpointy, kolejka offline)
│   │   └── src/main/kotlin/com/gbstudiopro/core/database/
│   │       ├── StudioDatabase.kt
│   │       ├── dao/ProjectDao.kt
│   │       └── dao/AgentCheckpointDao.kt
│   ├── core-rendering/       # wrapper Filament 1.82.0 + materiały *.filamat offline
│   │   ├── build.gradle.kts
│   │   ├── src/main/assets/materials/  # shadery PBR i filtr Cieszyn Noir (matc)
│   │   └── src/main/kotlin/com/gbstudiopro/core/rendering/
│   │       ├── FilamentViewport.kt
│   │       ├── GltfSceneController.kt
│   │       └── NoirPostProcessConfig.kt
│   ├── core-audio/           # odsłuch binauralny, bridge Wwise/FMOD, normalizacja
│   │   └── src/main/kotlin/com/gbstudiopro/core/audio/
│   │       ├── BinauralPreviewEngine.kt
│   │       ├── PolishTextNormalizer.kt   # liczebniki/kwoty dla TTS
│   │       └── WwiseSoundBankInspector.kt
│   ├── core-haptics/         # haptyka Android 16 (Builder + fallback)
│   │   └── src/main/kotlin/com/gbstudiopro/core/haptics/
│   │       ├── StudioHapticsEngine.kt
│   │       └── HeartbeatPatternLibrary.kt
│   └── core-godot-embed/     # osadzony Godot 4 dla gier 2D/3D na Androidzie
│       ├── build.gradle.kts
│       └── src/main/kotlin/com/gbstudiopro/core/godot/
│           └── GodotRunnerActivity.kt
│
├── feature/                  # moduły funkcjonalne (ekrany IDE)
│   ├── feature-dashboard/            # lista projektów, wybór skali (2D → AAA UE5.8)
│   ├── feature-ai-director/          # czat z agentami, graf LangGraph, bramki HITL
│   ├── feature-narrative-flowchart/  # edytor drzew decyzji (rozdziały, gałęzie)
│   ├── feature-asset3d-studio/       # generator 3D (Meshy/Tripo/Rodin/TRELLIS.2) + Filament
│   ├── feature-character-creator/    # karty postaci, prompty 3D, mimika/ubrania
│   ├── feature-dubbing-lab/          # zgody, klonowanie głosu, ElevenLabs/Chatterbox, lip-sync
│   ├── feature-cutscene-sequencer/   # oś czasu kamery, split-screen, QTE, Audio2Face
│   ├── feature-sfx-music-lab/        # Stable Audio 2.5/3.0, RTPC, SoundBanki
│   ├── feature-settings-architect/   # kreator menu gry (rozgrywka, sterowanie, grafika, audio, dostępność)
│   └── feature-build-deploy/         # zdalny build UE5.8 (ASTC), testy 16 KB ELF, Google Play
│
├── native/                   # C++ (NDK r28+), wyrównanie 16 KB
│   ├── CMakeLists.txt        # -Wl,-z,max-page-size=16384 dla starszych NDK
│   └── src/
│       ├── audio_dsp_bridge.cpp      # filtry niskoopóźnieniowe (szum uszny, low-pass paniki)
│       └── usd_mesh_validator.cpp    # budżet trójkątów i UV pod mobilne GPU
│
├── orchestrator/             # backend wieloagentowy (Python 3.12+)
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── .env.example          # klucze API (LLM, ElevenLabs, Meshy, Tripo, Rodin, Stable Audio)
│   ├── config/
│   │   ├── models.yaml           # routing modeli i limity budżetu per projekt
│   │   ├── mcp_servers.yaml      # endpointy MCP (UE 5.8, Blender, audio)
│   │   └── compliance_eu.yaml    # blokada Hunyuan3D dla UE/UK, zgody głosowe
│   ├── graph/
│   │   ├── studio_state.py       # wspólny stan grafu (TypedDict/Pydantic)
│   │   ├── production_graph.py   # graf LangGraph, checkpointy, interrupt HITL
│   │   └── recovery_policies.py  # ponowienia, fallbacki, budżet GPU
│   ├── crews/                # zespoły ról CrewAI
│   │   ├── narrative_crew.py     # reżyser fabuły, dialogi, architekt QTE
│   │   ├── art_3d_crew.py        # koncepcje, generatory 3D, retopologia
│   │   ├── audio_dubbing_crew.py # dubbing PL, SFX, kompozytor adaptacyjny
│   │   └── qa_release_crew.py    # wydajność mobilna, 16 KB ELF, licencje
│   ├── mcp_adapters/
│   │   ├── ue58_mcp_client.py    # HTTP MCP UE 5.8 (http://localhost:8000/mcp)
│   │   ├── blender_mcp_client.py # retopologia (Quadify), eksport OpenUSD/glTF
│   │   └── audio_pipeline_mcp.py # ElevenLabs, Chatterbox, Stable Audio, Audio2Face
│   └── pipelines/
│       ├── voice_dubbing_pipeline.py # normalizacja PL → TTS → walidacja → Audio2Face
│       ├── mesh_to_usd_pipeline.py   # generowanie → retopologia quad → LoD → OpenUSD
│       └── ue_android_builder.py     # headless UAT (Android ASTC + Vulkan)
│
├── schemas/                  # kontrakty Kotlin ↔ Python
│   ├── project_manifest.schema.json
│   ├── chapter_script.schema.json
│   ├── character_bible.schema.json
│   ├── audio_event_manifest.schema.json
│   └── legal_consent_record.schema.json  # zgody na klonowanie głosu (RODO/AI Act)
│
├── templates/                # szablony startowe Tier 1–4
│   ├── tier1_godot_2d_starter/
│   ├── tier2_godot_3d_arcade/
│   └── tier4_czlowiek_roku_aaa/  # szablon referencyjny — treść poza publicznym repo
│       ├── gdd_master.json           # struktura: 4 akty, 70 rozdziałów
│       ├── menu_and_settings.json    # tło dynamiczne + 6 sekcji ustawień UI
│       ├── characters/               # >50 profili (treść poza repo)
│       ├── acts/                     # akt1 (rozdz. 1–14), akt2 (15–41),
│       │                             # akt3 (42–62), akt4 (63–70)
│       ├── post_game/                # moduł „Akt Oskarżenia", statystyki
│       ├── dlc_farsa/                # 3 rozdziały DLC
│       ├── audio_wwise/              # RTPC (stres, tętno), stany, SoundBanki PL/EN
│       └── ue58_project_stub/
│           ├── CzlowiekRoku.uproject     # wtyczki ModelContextProtocol, ToolsetRegistry
│           └── Config/DefaultEngine.ini  # Vulkan Mobile Forward, ASTC, profil noir
│
└── ci/                       # jakość i zgodność Google Play
    ├── verify_16kb_alignment.sh   # ELF 16384 B przez readelf/apkanalyzer
    ├── test_fgs_timeouts.sh       # limit FGS przez adb shell am compat enable
    └── github_workflows/
        ├── android_build.yml
        └── orchestrator_tests.yml
```

## 4. Kluczowe pliki konfiguracyjne i kod referencyjny

### 4.1. `gradle/libs.versions.toml`

Wersje pomocnicze (room, workManager, ktor, serialization) dokument
podaje jako punkty startowe do dopasowania przy synchronizacji
projektu z repozytorium Maven.

```toml
# gradle/libs.versions.toml
[versions]
agp = "9.2.1"
kotlin = "2.3.10"
composeBom = "2026.11.01"
filament = "1.82.0"
# Wersje pomocnicze przykładowe — dopasuj do aktualnego repozytorium Maven przy pierwszym buildzie:
room = "2.7.0"
workManager = "2.10.1"
ktor = "3.0.3"
serialization = "1.8.0"

[libraries]
androidx-compose-bom = { group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }
androidx-compose-ui = { group = "androidx.compose.ui", name = "ui" }
androidx-compose-material3 = { group = "androidx.compose.material3", name = "material3" }
androidx-work-runtime = { group = "androidx.work", name = "work-runtime-ktx", version.ref = "workManager" }
google-filament-android = { group = "com.google.android.filament", name = "filament-android", version.ref = "filament" }
google-filament-gltfio = { group = "com.google.android.filament", name = "gltfio-android", version.ref = "filament" }
google-filament-utils = { group = "com.google.android.filament", name = "filament-utils-android", version.ref = "filament" }
ktor-client-okhttp = { group = "io.ktor", name = "ktor-client-okhttp", version.ref = "ktor" }
kotlinx-serialization-json = { group = "org.jetbrains.kotlinx", name = "kotlinx-serialization-json", version.ref = "serialization" }

[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
android-library = { id = "com.android.library", version.ref = "agp" }
kotlin-compose = { id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }
kotlin-serialization = { id = "org.jetbrains.kotlin.plugin.serialization", version.ref = "kotlin" }
```

### 4.2. `app/src/main/AndroidManifest.xml`

Typy usług pierwszoplanowych wymagane od Androida 14+, powiadomienia,
haptyka (`VIBRATE`).

```xml
<!-- app/src/main/AndroidManifest.xml -->
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.VIBRATE" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_DATA_SYNC" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PROCESSING" />

    <application
        android:name=".StudioApplication"
        android:allowBackup="true"
        android:label="Game Builder Studio PRO"
        android:theme="@style/Theme.GameBuilderStudioPro">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:configChanges="orientation|screenSize|colorMode">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <!-- Usługa ograniczona 6-godzinnym timeoutem w Androidzie 15/16 -->
        <service
            android:name=".service.AssetSyncService"
            android:exported="false"
            android:foregroundServiceType="dataSync|mediaProcessing" />
    </application>
</manifest>
```

### 4.3. Haptyka — `StudioHapticsEngine.kt`

Docelowo `VibrationEffect.Builder` (Android 16 26Q4) z fallbackiem do
`VibrationEffect.Composition` albo `createWaveform`. Szkielet
kompatybilny z Androidem 11+; sprawdzanie `areAllPrimitivesSupported`,
bo Composition nie ma automatycznego fallbacku. (W źródle import
`android.content.Context` był uszkodzony znacznikami span — zapisano
poprawną postać.)

```kotlin
// core/core-haptics/src/main/kotlin/com/gbstudiopro/core/haptics/StudioHapticsEngine.kt
package com.gbstudiopro.core.haptics

import android.content.Context
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager

class StudioHapticsEngine(context: Context) {
    private val vibrator: Vibrator = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
        context.getSystemService(VibratorManager::class.java).defaultVibrator
    } else {
        @Suppress("DEPRECATION")
        context.getSystemService(Context.VIBRATOR_SERVICE) as Vibrator
    }

    /** Odtwarza sekwencję podwójnego uderzenia serca (lub-dub) skalowaną poziomem stresu (0f..1f). */
    fun playHeartbeatPulse(stressLevel: Float) {
        if (!vibrator.hasVibrator()) return
        val clamped = stressLevel.coerceIn(0f, 1f)
        val gapMs = (700L - (420L * clamped)).toLong()
        val strongAmp = (110 + (145 * clamped)).toInt().coerceIn(1, 255)
        val weakAmp = (65 + (95 * clamped)).toInt().coerceIn(1, 255)

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R &&
            vibrator.areAllPrimitivesSupported(VibrationEffect.Composition.PRIMITIVE_THUD)
        ) {
            val comp = VibrationEffect.startComposition()
                .addPrimitive(VibrationEffect.Composition.PRIMITIVE_THUD, 0.45f + 0.55f * clamped, 0)
                .addPrimitive(VibrationEffect.Composition.PRIMITIVE_THUD, 0.25f + 0.45f * clamped, 140)
                .compose()
            vibrator.vibrate(comp)
            return
        }

        val timings = longArrayOf(0, 65, 110, 50, gapMs)
        val amplitudes = intArrayOf(0, strongAmp, 0, weakAmp, 0)
        val effect = if (vibrator.hasAmplitudeControl()) {
            VibrationEffect.createWaveform(timings, amplitudes, -1)
        } else {
            VibrationEffect.createWaveform(longArrayOf(0, 65, 110, 50), -1)
        }
        vibrator.vibrate(effect)
    }
}
```

### 4.4. Orkiestrator — `orchestrator/graph/production_graph.py`

LangGraph: jawna kontrola przepływu, checkpointy, `interrupt` przed
operacjami kosztownymi albo ingerującymi w projekt UE 5.8.

```python
# orchestrator/graph/production_graph.py
from typing import Literal, TypedDict
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

class StudioProductionState(TypedDict):
    project_id: str
    tier: Literal["TIER1_2D", "TIER2_3D", "TIER3_AA", "TIER4_AAA"]
    region: str  # np. "EU" -> blokuje modele wyłączone licencyjnie w UE
    chapter_id: str
    gdd_approved: bool
    assets_usd_paths: list[str]
    dubbing_wav_paths: list[str]
    sfx_paths: list[str]
    build_status: str

def generate_gdd_and_dialogue(state: StudioProductionState) -> dict:
    # Wywołanie zespołu CrewAI (narrative_crew) + normalizacja tekstu PL dla TTS
    return {"gdd_approved": False}

def hitl_budget_gate(state: StudioProductionState) -> dict:
    # Zatrzymuje graf i czeka na akceptację użytkownika w aplikacji Android
    decision = interrupt({
        "action": "APPROVE_PRODUCTION_BATCH",
        "chapter_id": state["chapter_id"],
        "tier": state["tier"],
        "note": "Zatwierdź budżet API (3D + dubbing PL + SFX) przed generowaniem."
    })
    return {"gdd_approved": bool(decision.get("approved", False))}

def generate_3d_and_audio_parallel(state: StudioProductionState) -> dict:
    # Router wybiera TRELLIS.2 / Tripo / Meshy zamiast Hunyuan3D dla regionu EU
    return {"assets_usd_paths": [], "dubbing_wav_paths": [], "sfx_paths": []}

def assemble_via_ue58_mcp(state: StudioProductionState) -> dict:
    # Komunikacja z http://localhost:8000/mcp w Unreal Engine 5.8 (lub Godot 4 dla Tier 1-2)
    return {"build_status": "ASSEMBLED_READY_FOR_ASTC_COOK"}

def build_production_graph():
    builder = StateGraph(StudioProductionState)
    builder.add_node("narrative_gdd", generate_gdd_and_dialogue)
    builder.add_node("budget_gate", hitl_budget_gate)
    builder.add_node("media_generation", generate_3d_and_audio_parallel)
    builder.add_node("engine_assembly", assemble_via_ue58_mcp)

    builder.add_edge(START, "narrative_gdd")
    builder.add_edge("narrative_gdd", "budget_gate")
    builder.add_conditional_edges(
        "budget_gate",
        lambda s: "media_generation" if s["gdd_approved"] else END,
    )
    builder.add_edge("media_generation", "engine_assembly")
    builder.add_edge("engine_assembly", END)
    return builder.compile(checkpointer=MemorySaver())
```

## 5. System wieloagentowy i MCP

Od UE 5.8 (czerwiec 2026 wg dokumentu) silnik zawiera eksperymentalną
wtyczkę ModelContextProtocol: endpoint HTTP
`http://localhost:8000/mcp`, rejestr narzędzi *Toolset Registry*.
Dla UE 5.4–5.7 adapter może przełączać się na serwery społecznościowe
(ue-mcp dla UE 5.4–5.9, EngineWire dla UE 5.0–5.8).

| Agent / zespół | Orkiestracja | Narzędzia i MCP | Zadanie | Ryzyka i zabezpieczenia |
|---|---|---|---|---|
| Reżyser Narracji (GDD) | CrewAI w węźle LangGraph | Baza wektorowa projektu, walidator JSON Schema | Akty, rozdziały, drzewa wyborów, dialogi, QTE | Kontrola spójności stanów, brak ślepych uliczek i „Game Over", gdzie scenariusz tego wymaga |
| Grafik 3D i Retopologii | LangGraph + Blender MCP | Meshy, Tripo, Rodin, TRELLIS.2, Quadify/QuadRemesher, OpenUSD v26.11.1 | Modele z opisu/referencji, siatka quad, tekstury PBR, LoD | Blokada Hunyuan3D dla UE, Wielkiej Brytanii i Korei Płd. |
| Animacji i Lip-Sync | Potok GPU + MCP | NVIDIA Audio2Face (MIT), UE 5.8 Retarget Override Sets | Animacja twarzy, mikroekspresje, synchronizacja ust | Walidacja proporcji postaci i ubrań (Chaos Cloth w UE 5.8) |
| Reżyser Dubbingu PL | LangGraph + HITL | ElevenLabs / Dubbing v2.5, lokalnie Chatterbox / Qwen3-TTS | Normalizacja PL, synteza z emocjami, zgody na klonowanie | Blokada XTTS-v2 (CPML niekomercyjna) i Fish Audio S2-Pro bez płatnej licencji |
| Projektant SFX i Muzyki | CrewAI + Leap/Stability MCP | Stable Audio 2.5/3.0, Wwise 2026.1 / FMOD / MetaSounds | Środowisko, adaptacyjne podkłady, RTPC tętna, binaural | ElevenLabs Sound Effects v2 wycofywane 1 marca 2027 r. (wg rohitai.com) — główny potok Stable Audio/MetaSounds |
| Inżynier Silnika i Builda | LangGraph + UE 5.8 MCP | UE 5.8 MCP + headless UAT + readelf | Poziomy, oświetlenie, paczkowanie Android (ASTC), ELF 16 KB | MCP UE 5.8 nie wstrzykuje wejścia do PIE — osobny toolset testów |

## 6. Potok multimedialny: 3D, dubbing PL, cutscenki, SFX, audio 3D

### 6.1. Generatory 3D i licencje w UE (listopad 2026 wg dokumentu)

| Narzędzie | Plan wejściowy / API (USD) | Koszt 1 modelu | Licencja komercyjna i UE | Zastosowanie |
|---|---|---|---|---|
| Tripo AI | Pro 20 USD/mies. (rocznie, 3 000 kredytów) | 0,10–0,30 USD | Tak na płatnych planach, modele prywatne | Seryjne rekwizyty |
| Meshy (6/7.1) | Starter 10 USD (250 kred.), Pro 20 USD (1 000 kred.) | 0,20–0,40 USD (API: 30 kred. textured I23D) | Tak na płatnych; Free = CC BY 4.0 | Główny potok PBR, GLB/FBX/USDZ |
| Rodin (Hyper3D) | Creator 30 USD/mies.; API od Business 120 USD/mies. | 0,29 USD (Business) – 0,50 USD (Creator) | Tak na płatnych, zasoby prywatne | Hero assety, postacie kluczowe |
| 3D AI Studio | Basic 19 USD/mies. (1 000 kred.), Studio 29 USD/mies. (3 500 kred.) | 0,17–0,41 USD | Jeden bilans kredytów + API i MCP | Małe zespoły, wiele silników |
| TRELLIS.2 (Microsoft) | Open-weight, własne GPU | 0,08–0,15 USD przez agregator | **MIT** — pełna zgodność UE/UK | Hosting własny (RunPod), prywatność |
| Hunyuan3D (Tencent) | Prepaid API od 15 USD / 1 000 kredytów | 0,33–0,63 USD | **Wyłącza UE, Wielką Brytanię i Koreę Płd.** | Domyślnie wyłączony (`compliance_eu.yaml`) |

Siatki przechodzą automatyczną retopologię w Blenderze (Quadify:
producent podaje do 98% konwersji do czystych czworokątów w 5–8 s dla
siatek 5k–15k ścianek), potem zapis jako **OpenUSD v26.11.1** z LoD
oraz skompresowany glTF 2.0 do podglądu w aplikacji.

### 6.2. Dubbing polski, klonowanie głosu, lip-sync

Testy NarzędziaIT (wrzesień 2026): nawet ElevenLabs błędnie czyta
liczebniki, kwoty i skróty (np. 1249,99 zł). `PolishTextNormalizer`
i `voice_dubbing_pipeline.py` zamieniają cyfry, daty, kwoty i adresy
na formę słowną przed TTS.

| Silnik TTS | Koszt / plan (grudzień 2026) | Polski | Licencja i klonowanie | Uwagi |
|---|---|---|---|---|
| ElevenLabs (chmura) | Starter 6 USD (30k kred.), Creator 22 USD (121k), Pro 99 USD (600k); API 0,04–0,10 USD/1k znaków; Dubbing v2.5: 2,20 USD/min (13 500 kred./min) | Najwyższa jakość (74–90 języków wg modelu) | Komercyjna od Starter; klonowanie profesjonalne od Creator | Free bez praw komercyjnych; dubbing liczony per język |
| Chatterbox TTS (lokalny) | 0 USD licencji, własne GPU | 23 języki, ekspresja emocji | **MIT**, komercyjnie, znak wodny audio | Open source do prototypowania i chmury GPU |
| Qwen3-TTS (lokalny) | 0 USD, 0,6B/1,7B | Wielojęzyczny, streaming od 97 ms | **Apache 2.0**, klonowanie z 3 s | Dialogi NPC o niskim opóźnieniu |
| XTTS-v2 (Coqui) | 0 USD | 17 języków, popularny dla polskiego | **Niekomercyjna (CPML 1.0.0)** | Zablokowany w eksporcie komercyjnym |
| Fish Audio S2-Pro | 4B, hosting własny albo płatne API | Ponad 80 języków | **Płatna licencja** (Research License) | Tylko badania bez osobnej umowy |

`legal_consent_record.schema.json` wymusza pisemną zgodę każdej osoby
klonowanej głosowo. Ścieżki WAV trafiają do **NVIDIA Audio2Face**
(MIT, wrzesień 2025) — krzywe animacji twarzy i lip-sync do cutscenek
UE 5.8.

### 6.3. SFX, muzyka adaptacyjna, binaural 3D

ElevenLabs Sound Effects v2 wycofywane 1 marca 2027 r. (rohitai.com),
więc SFX i tła muzyczne oparto o **Stable Audio 2.5/3.0** (w tym
open-weight Small SFX/Small/Medium z LoRA na własnej bibliotece)
i proceduralny **UE5 MetaSounds**.

| Komponent | Model / licencja (2026) | Możliwości | Rola |
|---|---|---|---|
| Stable Audio 2.5 API | 0,20 USD/wynik (Stability) lub 0,27 USD (Leap z MCP); Solo 12, Session 30, Producer 90, Studio 199 USD | Do 3 min (2.5), 44,1 kHz stereo, inpainting, audio-to-audio; komercyjnie dla firm < 1 mln USD przychodu | Tła, ambiensy, efekty; 3.0 wydłuża limit do >6 min |
| Wwise 2026.1 | Zależna od skali projektu | Tempest 3D AudioTech (binauralizacja), pokoje/portale, dyfrakcja, SoundBanki, RTPC | Middleware AAA (Tier 3–4), RTPC tętna i odcięcia basów w panice |
| FMOD Studio | 0 USD indie (<200 tys. USD przychodu), potem 5 000 USD/projekt | Workflow DAW, Live Update | Alternatywa Tier 2–3 |
| Steam Audio | Darmowy plugin HRTF | Integracja Wwise/FMOD/UE/Unity, okluzja i odbicia ray-traced (Embree BVH) | Binaural HRTF bez zamykania w jednym middleware |
| UE5 MetaSounds | Wbudowany w UE | Grafy DSP na poziomie próbek | Synteza proceduralna, modulacja w locie |

## 7. Skalowanie Tier 1–4 i szablon „Człowiek Roku" (strukturalnie)

| Poziom | Silnik | Grafika i cutscenki | Audio i dubbing | Przykład |
|---|---|---|---|---|
| Tier 1: Hyper-Casual 2D | Wbudowany Godot 4 (lokalnie w APK) | Sprity 2D, animacje UI, bez cutscenek filmowych | Krótkie SFX (Stable Audio Small SFX / MetaSounds) | Zręcznościowe, quizy, visual novel bez dubbingu |
| Tier 2: Indie 3D mobilne | Godot 4 / podgląd Filament | glTF 2.0 z Tripo/TRELLIS.2, podstawowy PBR | FMOD (free indie) + narrator TTS (Chatterbox/ElevenLabs Starter) | Logiczne 3D, symulatory, krótkie horrory |
| Tier 3: Narracyjne AA | UE 5.8 (Vulkan Mobile Forward, ASTC) | Hero assety PBR (Meshy/Rodin), podstawowy lip-sync Audio2Face | Wwise/FMOD + dubbing PL (ElevenLabs Creator/Pro) | Detektywistyczne, krótkie dramaty (5–15 rozdziałów) |
| Tier 4: AAA Interactive Drama | UE 5.8 (MCP + farma GPU, Android ASTC / Desktop) | OpenUSD v26.11.1, pełny lip-sync, Chaos Cloth, Accumulation DoF, filtr „Cieszyn Noir" | Wwise 2026.1 (Tempest binaural + RTPC + SoundBanki), pełny dubbing, haptyka serca | „Człowiek Roku" — 4 akty, 70 rozdziałów, >50 postaci |

Szablon `templates/tier4_czlowiek_roku_aaa/` w postaci maszynowej dla
agentów — struktura:

- `gdd_master.json` — 4 akty (rozdziały 1–14, 15–41, 42–62, 63–70),
  cytaty przewodnie i mechaniki per rozdział;
- `menu_and_settings.json` — tło dynamiczne degradujące się z
  postępem gry oraz 6 sekcji ustawień: *Rozgrywka* (trudność QTE,
  widoczność drzewa decyzji, ostrzeżenia psychologiczne),
  *Sterowanie* (mapowanie, haptyka pulsu, żyroskop/panel dotykowy),
  *Grafika i Wideo* (filtr noir, ziarno, desaturacja, HUD, profile
  RT/Vulkan), *Dźwięk* (mikser, binaural 3D), *Dostępność*
  (daltonizm protanopia/deuteranopia/tritanopia, „przytrzymaj zamiast
  klikaj" dla QTE, powiększone napisy), *Dodatki* (flowchart, moduł
  post-game, DLC);
- `characters/` — ponad 50 profili wizualnych i wokalnych pogrupowanych
  w protagonistów, antagonistów, rodzinę/sojuszników i świadków
  systemowych (treść poza publicznym repo);
- `acts/` — 70 rozdziałów z mechanikami typu: minigry oddechu,
  skanowanie komunikatora, QTE kontroli emocji, inwersja sterowania,
  symulator studia fotograficznego, teleobiektyw, zablokowany pokój,
  pisanie listu; projekt celowo bez optymalnego zwycięstwa;
- `post_game/` — wirtualny pokój dowodowy „Akt Oskarżenia" (tablica
  śledcza) i sekcja statystyk;
- `dlc_farsa/` — 3 surrealistyczne rozdziały DLC;
- `audio_wwise/` — RTPC stresu i tętna, stany, SoundBanki PL/EN;
- `ue58_project_stub/` — projekt UE z wtyczkami MCP i profilem noir.

## 8. Koszty infrastruktury GPU i API (grudzień 2026 wg dokumentu)

Stawki publiczne listopad/grudzień 2026 (RunPod, AWS EC2, ElevenLabs,
Stable Audio, dostawcy 3D). Hosting własny modeli otwartych
(TRELLIS.2, Chatterbox, Audio2Face) obniża koszt jednostkowy przy
skali, ale wymaga wynajmu GPU.

| Zasób | Stawka (USD, IV kw. 2026) | Mała gra (Tier 2: 30 modeli, 15 min mowy, 20 SFX) | AAA (Tier 4: 250 modeli, 180 min mowy PL, 120 SFX/utworów, 100 h GPU) |
|---|---|---|---|
| Modele 3D | 0,10–0,30 USD/model (Tripo/Meshy) lub 0,25 USD (3D AI Studio Studio) | 30 × 0,25 = **7,50 USD** (z 3× odrzutem **22,50 USD**) | 250 × 0,25 = **62,50 USD** (z 3× odrzutem **187,50 USD**) |
| Dubbing PL (TTS) | Creator 22 USD (121k kred.) / Pro 99 USD (600k); 1 min ≈ 1 000 kred. (+30% poprawki) | 15 min × 1,3 ≈ 19,5k kred. → Starter **6,00 USD** | 180 min × 1,3 ≈ 234k kred. → Pro **99,00 USD** (lub ~0 USD TTS na własnym GPU, Chatterbox MIT) |
| SFX i muzyka | Stable Audio 2.5 API 0,20 USD/generacja; Solo 12 / Session 30 USD | Solo **12,00 USD** (660 kred. / ~165 miksów) | Session **30,00 USD** (1 800 kred. / ~450 miksów) lub API 120 × 3 × 0,20 = **72,00 USD** |
| GPU i storage | RunPod RTX 4090 24 GB: 0,34 USD/h Community, 0,89 Secure; A100 80 GB 1,19–2,09; AWS G5 (A10G) od 1,006 | 5 h × 0,34 = **1,70 USD** | 100 h × 0,89 = **89,00 USD** + storage 500 GB × 0,07 = **35,00 USD/mies.** |
| Middleware audio | FMOD 0 USD (<200 tys. USD przychodu); Wwise wg skali | **0,00 USD** | Zależne od licencji/budżetu |
| **Suma (bez VAT i licencji LLM/UE)** | — | **ok. 27–42 USD** | **ok. 316–483 USD / cykl** (ze storage 500 GB) |

Ograniczenia kalkulacji: bez tokenów LLM orkiestratora i VAT. Przy
>3–4 rundach poprawek ElevenLabs Dubbing v2.5 (13 500 kred./min per
język) koszt rośnie wielokrotnie szybciej niż TTS ze skryptu — dubbing
generować w trybie skryptowym TTS + Audio2Face, Dubbing v2.5 tylko do
lokalizacji gotowych cutscenek wideo.

## 9. Lista kontrolna przed publikacją w Google Play

1. **16 KB strony pamięci (termin 1 lutego 2027 r.)**: wszystkie moduły
   natywne (native/, Filament, Godot 4, UE 5.8) przez **NDK r28+**
   albo flagi `-Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384`.
   Weryfikacja `apkanalyzer` i `readelf -h lib*.so` (Page size 16384),
   test na emulatorze Android 15/16 ARM64 16 KB.
2. **Limity Foreground Service (Android 15/16)**: `Service.onTimeout()`
   z `stopSelf()` w `AssetSyncService.kt`; wielogodzinne transfery do
   WorkManager / zadań inicjowanych przez użytkownika; test
   `adb shell am compat enable FGS_INTRODUCE_TIME_LIMITS <package>`.
3. **Audyt licencji AI i prywatności (UE/Polska)**: blokada Hunyuan3D
   dla UE/UK, usunięcie XTTS-v2 z potoków komercyjnych, zamiana
   ElevenLabs Sound Effects v2 przed **1 marca 2027 r.**, archiwizacja
   pisemnej zgody przed klonowaniem głosu
   (`legal_consent_record.schema.json`).
4. **Bezpieczeństwo agentów i VCS**: MCP UE 5.8 tylko localhost albo
   izolowany tunel VPN do chmury GPU; projekt w Git/LFS i Perforce;
   bramka człowieka przed destrukcyjną modyfikacją scen i obciążeniem
   budżetu API.
5. **60 FPS i pamięć graficzna**: profilowanie Filament i buildów ASTC
   (Android Performance Analyzer, urządzenia Pixel z Androidem 16/17),
   redukcja wierzchołków i kompresja tekstur do czasu klatki
   < 16,66 ms.
