# Game Builder — scalenie sześciu dokumentów w jedną całość

Data: 2026-12-30. Dokumenty źródłowe w repozytorium Chat-:

- `docs/OMEGA-GENESIS-2027.md` + `docs/OMEGA-GENESIS-ANALIZA.md`
- `docs/OMNI-FORGE.md` + `docs/OMNI-FORGE-ANALIZA.md`
- `docs/GAME-BUILDER-STUDIO-PRO.md` (szablon „Człowiek Roku" ujęty
  strukturalnie; treść osobista poza publicznym repo)
- `docs/OMEGA-X-MOBILE-STUDIO.md` (warstwa natywna/wydajnościowa:
  C++23, Vulkan 1.4, inferencja lokalna, 16 KB, ADPF, eksport
  na urządzeniu)
- `docs/NO-CODE-BUILDBOX-MAX.md` (warstwa no-code: Mind Map,
  Smart Assets, JSON IR, Sandbox Preview, Kreator Gier, węzły
  monetyzacji, Dual-Engine Cloud Forge Unity 6 / UE 5.9 BYOL)
- `docs/GAME-BUILDER-STUDIO-PRO-QD.md` (drugi wariant Studio PRO:
  baza wiedzy Quantic Dream, 6 agentów MCP, llama.cpp KleidiAI +
  LiteRT-LM, Oboe, DataStore+Tink, AI packs, Play AI policy)

Odniesienia: rejestr `docs/COMPONENTS.md` (235 pozycji),
`docs/ANALIZA_WSZYSTKICH_REPO.md` (774 repo), `docs/ANALIZA_RYNKU.md`,
`intake/` (22 paczki).

## Werdykt w jednym zdaniu

Sześć dokumentów opisuje **jeden produkt na sześciu poziomach**:
OMEGA-GENESIS to wizja (mobilny klient, paczka `.oxg`, offline),
OMNI-FORGE to dyscyplina produkcji (role, GDD, bramki, router,
walidatory, zapora licencyjna), Game Builder Studio PRO to konkretna
aplikacja Android, która to realizuje (moduły `core/` + `feature/`,
Filament, osadzony Godot, orkiestrator, schematy JSON, CI 16 KB),
OMEGA-X Mobile Studio to warstwa natywna/wydajnościowa pod nią
(rdzeń C++23, inferencja lokalna, 16 KB, ADPF, telemetria,
eksport na urządzeniu), a dokument no-code/Buildbox Max to warstwa
użytkownika nad nią (Mind Map, Smart Assets, Kreator Gier i wspólny
format projektu JSON IR), a wariant QD Studio PRO to **warstwa
narracyjna i bezpieczeństwa** (baza wiedzy Quantic Dream, agenci
MCP w aplikacji, tor KleidiAI CPU, Oboe, Tink, walidator GGUF,
bramka Play AI policy) —
budujemy jedną aplikację **Chat+ z modułem Game Builder**, lokalnie
na Godocie z lokalnym LLM i kosztem startu 0 zł, a warstwy AAA/UE5.8,
farmy GPU i płatnych API zostają opcjonalnymi adapterami na później,
nie warunkiem startu.

## 1. Co każdy dokument wnosi (i czego nie wnosi)

| Dokument | Wkład do całości | Czego nie dostarcza / co odrzucamy |
|---|---|---|
| **OMEGA-GENESIS 2027** | Wizja produktu: klient mobilny, deterministyczna gra offline w jednej paczce `.oxg`, provenance/C2PA i zgodność AI Act, audio MIT/Apache (Kokoro, Chatterbox, ACE-Step, Steam Audio), licencyjna selekcja modeli (MIT/Apache only, TRELLIS.2 zamiast Hunyuan3D w UE) | „Kompilator AAA open world z formalną weryfikacją", 175 ról jako system, hub D2C 92%, liczby rynkowe i KPI bez źródeł, budżety RAM/FPS bez pomiarów |
| **OMNI-FORGE** | Dyscyplina produkcji: jeden właściciel funkcji, router skilli z kompresją kontekstu i progressive disclosure, role z izolacją silników, 16-sekcyjne GDD, bramki jakości, placeholder-first, `confirmOverUsd`, adaptacyjne MCP (Tryb 0/1/2), walidatory grafów/assetów, AI Asset Ledger, zapora licencyjna IPC/MCP dla GPL (WASD-Engine) | „Wszystkie silniki w historii" jako implementacja (matryca Tier 1–5 to klasyfikacja), meta-adaptery zero-shot i `exe2code` cudzych binariów, dowód Z3/TLA+ braku soft-locków całej gry, Genesis/Newton i world models jako runtime, benchmarki wewnętrzne jako fakty |
| **Game Builder Studio PRO** | Konkretna aplikacja: monorepo Android Kotlin/Compose z modułami `core/` (designsystem, model, network, database, rendering/Filament, audio, haptics, godot-embed) i `feature/` (dashboard, ai-director, narrative-flowchart, asset3d-studio, character-creator, dubbing-lab, cutscene-sequencer, sfx-music-lab, settings-architect, build-deploy), schematy JSON Kotlin↔Python, haptyka serca z fallbackami, normalizacja polskiego TTS, CI 16 KB ELF i testy FGS, lista kontrolna Google Play, szablon narracyjny jako projekt weryfikacyjny | UE 5.8 + farma GPU + płatne API (ElevenLabs, Meshy/Tripo/Rodin, Stable Audio, Wwise) jako ścieżka domyślna — to koszty i zależności, nie start; wersje AGP 9.2.1 / Compose BOM 2026.11.01 / Filament 1.82.0 / OpenUSD v26.11.1 niezweryfikowane buildem; orkiestrator LangGraph+CrewAI jako osobny backend Python zanim zadziała pętla lokalna |

| **OMEGA-X Mobile Studio** | Warstwa natywna: mmap modeli GGUF wyrównany do 16 KB, gramatyki wyjścia agenta (XGrammar-2 jako wzorzec walidacji JSON scen), alokator świadomy strony, ADPF/termika, Perfetto, KTX2/ASTC, SPSC dla wejścia, eksport APK na urządzeniu (wzorzec Godota), bramy walidacji 16 KB/termiczna/matematyczna/adaptacyjna | Własny silnik Vulkan zamiast Godota, T-MAC/BitNet i TurboQuant jako fundament inferencji (modele trójwartościowe i 3-bit KV to badania, nie ekosystem GGUF), HiRadix Tree, translacja CUDA→Vulkan, ray query/mesh shading jako wymóg, węzeł Blackwell, przyspieszenia symulacyjne 2,63×/3,94× jako fakty |
| **No-code / Buildbox Max** | Warstwa użytkownika: **JSON IR** jako otwarty, wersjonowany format projektu (sceny, graf, węzły, fizyka, ekonomia, reklamy) — kontrakt edytor ↔ silnik bez vendor lock-in; **Mind Map** przepływu scen, **Smart Assets** (asset + fizyka/logika), **Kreator Gier** (archetyp + styl), tryby Pocket/Tablet/Desktop, węzły monetyzacji (reklamy, Revive, sklep) i zgodność Play (DCL, Billing, UMP) jako wymagania projektowe; model **BYOL** dla kompilacji cudzymi silnikami | Osobny Sandbox Preview Runtime jako drugi silnik podglądu (podgląd robi osadzony Godot); Unity 6 / UE 5.9 i Cloud Forge jako ścieżka startowa (licencje, tantiemy, Sekcja 18 EULA do weryfikacji prawnej); Gemini Nano jako jedyne lokalne AI (tylko wybrane urządzenia, zimne wywołanie, UNAVAILABLE/BUSY); płatne API assetów i mediacja reklam jako fundament (koszt, konta, zgody); twierdzenia o EULA UE 5.9 z 10.12.2026, progach i cenach bez sprawdzenia u źródła |

| **Studio PRO — wariant QD** | Warstwa narracyjna i bezpieczeństwa: baza wiedzy Quantic Dream jako **szablon narracyjny i walidatory JSON IR** (DAG ze zmiennymi stanu i audytem ślepych uliczek, niewidoczne wybory, QTE fail-forward, gramatyka kamery PopCorn, budżety PBR/ORM, macierz lokalizacji); 6 agentów MCP w aplikacji z routingiem lokalny/companion; **llama.cpp + KleidiAI CPU** jako domyślny tor lokalny; Oboe do podglądu audio; DataStore+Tink; walidator GGUF SHA-256; AI packs; bramka Play AI policy (oznaczenie AI, zgłaszanie, filtry, log audytu) | Audio2Face-3D i companion GPU / UE Interchange jako warunek startu; LiteRT-LM/NPU jako fundament (kolizja `libLiteRtDispatch_*.so`, fragmentacja SoC); liczby QD (2 000 stron, 61 outcomes, 25 / 100–150 MB, 64 kamery) jako limity — to referencje historyczne; drugi, konkurencyjny szkielet aplikacji obok pierwszego Studio PRO |

Zasada scalenia z OMNI-FORGE obowiązuje też tutaj: **jeden właściciel
każdej funkcji**. Wizja nie pisze kodu, dyscyplina nie udaje silnika,
aplikacja nie obiecuje AAA, warstwa natywna nie zastępuje silnika.

## 2. Jedna architektura docelowa

```
Chat+ (Android, Kotlin/Compose) — jedna aplikacja
├── Rdzeń czatu i LLM lokalnego (z rejestru: NewGPT, llama.cpp/GGUF,
│   llmedge, Llamatik, localmind, hermes-mobile) — reżyser i agenci
│   działają na modelu lokalnym, klucze tylko w backendzie/env
├── Moduł Game Builder (feature/ ze Studio PRO, zawężone do MVP):
│   ├── dashboard projektów + wybór Tier (start: Tier 1–2 Godot)
│   ├── Kreator Gier (archetyp + styl) i Mind Map przepływu scen
│   │   (no-code) — edytują JSON IR, nie pliki silnika wprost
│   ├── Smart Assets: biblioteka assetów z gotową fizyką/logiką
│   │   (placeholder-first; generatory chmurowe tylko BYOK)
│   ├── ai-director: czat z rolami (3–6 aktywnych), bramki HITL,
│   │   confirmOverUsd, placeholder-first (OMNI-FORGE)
│   ├── narrative-flowchart: graf rozdziałów/wyborów + walidator
│   │   osiągalności (BFS, brak ślepych uliczek) — wspólny z OMEGA;
│   │   baza wiedzy QD: DAG, niewidoczne wybory, QTE fail-forward,
│   │   gramatyka kamery PopCorn jako szablony/walidatory JSON IR
│   ├── asset studio: podgląd glTF w Filamencie, walidatory assetów;
│   │   generatory 3D tylko jako opcjonalne adaptery po intake
│   ├── dubbing-lab: normalizacja PL → TTS lokalny (Chatterbox MIT /
│   │   Qwen3-TTS Apache-2.0 po intake) → zgody głosowe w schemacie;
│   │   podgląd audio Oboe (QD), eksport banków FMOD/Wwise po MVP
│   ├── settings-architect + haptics: menu gry, dostępność, haptyka
│   └── build-deploy: eksport Godot Android/Web, paczka .oxg,
│       weryfikacja 16 KB ELF, bramka wydania i provenance
├── Silnik produkcyjny: Godot 4 (MIT), sceny tekstowe, MCP Tryb 0
│   (edycja plików), osadzony podgląd/uruchamianie na telefonie
├── Dyscyplina produkcji (OMNI-FORGE): router skilli tylko Godot+web,
│   16-sekcyjne GDD, bramki, dziennik sesji, zapora licencyjna IPC/MCP
├── Kontrakty: **JSON IR** projektu (no-code) jako wspólny format
│   edytora, agentów i eksporterów + schematy JSON Studio PRO
│   (project_manifest, chapter_script, character_bible,
│   audio_event_manifest, legal_consent_record) + manifest .oxg
│   (ZIP + SHA-256 + provenance/C2PA)
├── Warstwa natywna (OMEGA-X + QD, zawężona do MVP): llama.cpp/GGUF
│   mmap 16 KB, tor CPU KleidiAI jako domyślny (Vulkan/NPU warunkowo
│   po teście urządzenia), gramatyki JSON wyjścia agenta, ADPF/
│   termika, Perfetto, KTX2/ASTC przez Godota, CI 16 KB, eksport
│   na urządzeniu, walidator GGUF SHA-256, DataStore+Tink
├── Bramka bezpieczeństwa i Play (QD): oznaczenie treści AI,
│   zgłaszanie w aplikacji, filtry wejścia/wyjścia, log audytu
│   promptów, AI packs tylko z wagami modeli (bez kodu/.so)
└── Adaptery opcjonalne (po MVP, BYOL, koszt po stronie użytkownika):
    UE 5.8/5.9 przez MCP i eksporter projektu, eksporter Unity 6,
    Cloud Forge na koncie GitHub/Unity użytkownika, Blender/GIMP za
    zaporą IPC, płatne API 3D/TTS/SFX, mediacja AppLovin/AdMob,
    Wwise/FMOD, orkiestrator LangGraph/CrewAI na stacji GPU,
    Audio2Face-3D/companion GPU i UE Interchange (QD), LiteRT-LM/NPU
```

Decyzje scalające, wprost:

1. **Jeden silnik na start: Godot.** OMEGA i OMNI-FORGE już to
   rozstrzygnęły (ANALIZA_RYNKU: Godot 4.8 MIT, eksport Android/Web,
   sceny tekstowe = tani Tryb 0). UE 5.8 ze Studio PRO wchodzi jako
   adapter Tier 3–4, nie jako fundament — binarne assety, MCP
   eksperymentalny, brak wstrzykiwania wejścia w PIE, licencja
   z tantiemami powyżej progu i wymóg stacji GPU.
2. **Lokalny LLM zamiast orkiestratora chmurowego.** Role i pętla
   produkcji działają na modelu GGUF w Chat+; LangGraph/CrewAI ze
   Studio PRO to wzorzec grafu stanowego z checkpointami i HITL,
   który implementujemy lekko w aplikacji (stan + bramki + dziennik),
   a pełny backend Python dokładamy dopiero, gdy pętla lokalna
   udowodni wartość. Koszt startu: 0 zł.
3. **Filament jako podgląd, nie drugi silnik.** `core-rendering`
   z podglądem glTF PBR ma sens w edytorze mobilnym; materiały
   prekompilowane `matc`. Jeśli osadzony Godot da ten sam podgląd
   taniej, Filament wypada — decyzja po prototypie, jeden właściciel
   podglądu 3D.
4. **Jedna paczka `.oxg`** (OMEGA) jako format dystrybucji offline:
   eksport Godot (APK/Web/PCK) + manifest + SHA-256 + provenance.
   Nie nośnik kodu wykonywalnego z sieci (Apple 2.5.2/4.7, sklepy).
5. **Jedne schematy JSON** ze Studio PRO jako kontrakty między
   aplikacją, agentami i szablonami; GDD 16-sekcyjne z OMNI-FORGE
   generuje się do `project_manifest`/`chapter_script`, nie żyje
   osobno.
6. **Jedna bramka wydania**: walidatory (graf, ekonomia, assety,
   16 KB ELF, FGS), skaner placeholderów, AI Asset Ledger
   (`.provenance.json`), zgodność Steam/AI Act/Google Play/Apple
   w zakresie faktycznie publikowanym.
7. **Zapora licencyjna bez wyjątków**: GPL (WASD-Engine, Blender,
   GIMP, libretro, reimplementacje Tier 3) tylko za IPC/MCP;
   walker bez kopiowania do weryfikacji LICENSE; modele wag tylko
   MIT/Apache-2.0 albo z osobnym intake i zgodą na warunki
   (Gemma Terms, DeepSeek License — patrz intake).

8. **Warstwa natywna służy Godotowi i LLM, nie konkuruje z nimi.**
   Z OMEGA-X bierzemy do MVP to, co wzmacnia istniejący stos:
   mmap GGUF i wyrównanie 16 KB w llama.cpp, gramatyki/JSON Schema
   na wyjściu agenta (mechanizm XGrammar-2, realizacja dostępna
   w llama.cpp), ADPF hinty i telemetrię Perfetto, KTX2/ASTC
   w potoku assetów Godota, bramkę CI 16 KB i eksport testowego
   APK na urządzeniu. Własny renderer Vulkan 1.4, wavefront 64 B
   i ray query to drugi silnik — odrzucone, jeden właściciel
   renderowania: Godot.
9. **Inferencja: GGUF, nie BitNet.** Rejestr i intake stoją na
   llama.cpp/GGUF (NewGPT, llmedge, Llamatik, modele katalogu).
   T-MAC/BitNet TQ2_0, TurboQuant 3-bit KV, HiRadix Tree,
   DejaVu/PowerInfer i LiteRT/QNN to kierunki badawcze wymagające
   własnych modeli i pomiarów; wchodzą co najwyżej jako eksperyment
   po MVP z bramką poprawności bitowej z dokumentu. OMEGA-GGUF v3
   nie zastępuje GGUF bez konwertera i zgodności wstecznej.
10. **JSON IR to wspólny format projektu — i to jest najcenniejszy
    wkład piątego dokumentu.** Mind Map, Smart Assets, Kreator Gier,
    agenci LLM i walidatory edytują jeden otwarty, wersjonowany
    JSON IR (sceny, graf przepływu, węzły logiczne, fizyka, ekonomia,
    miejsca reklam); eksporter tłumaczy go na sceny Godota (MVP),
    a po MVP opcjonalnie na projekt Unity 6 / UE 5.9. Dzięki temu
    no-code nie jest osobnym produktem, tylko widokiem na ten sam
    projekt, który buduje pętla OMNI-FORGE, a schematy Studio PRO
    stają się schematami JSON IR (walidacja gramatykami z OMEGA-X).
11. **Sandbox Preview = podgląd w osadzonym Godocie, nie osobny
    silnik.** Dokument no-code wymaga prekompilowanego interpretera
    JSON IR zgodnego z zakazem DCL Google Play; tę rolę spełnia
    Godot embed z Studio PRO uruchamiający wyeksportowaną scenę
    z JSON IR (kod interpretowany/deklaratywny, bez pobierania
    .so/DEX). Drugi runtime podglądu (2D+3D, fizyka, węzły) to
    duplikacja silnika — odrzucony, jeden właściciel podglądu.
    Deep link/QR do prototypu wchodzi dopiero z paczką `.oxg`.
12. **Unity 6 / UE 5.9 / Cloud Forge: tylko adaptery BYOL po MVP.**
    Eksport JSON IR do projektu Unity/UE i kompilacja na koncie
    GitHub/Unity użytkownika to sensowna ścieżka rozwoju, ale nie
    start: UE to tantiemy 5% powyżej 1 mln USD na produkt i Sekcja 18
    EULA (hosted platforms) wymagająca opinii prawnej, Unity to
    próg Personal 200 tys. USD i zakaz opakowywania runtime;
    twierdzenia dokumentu o EULA UE 5.9 z 10.12.2026 (publiczne forki,
    próg seats 10 mln USD, agenci AI) są niezweryfikowane i przed
    jakąkolwiek decyzją sprawdzamy je w pełnym tekście EULA u Epic.
    Gemini Nano/AICore tylko jako opcjonalny akcelerator na
    urządzeniach, które je mają — podstawą lokalnego AI zostaje
    GGUF z Chat+ (działa offline na każdym telefonie z rejestru),
    a płatne API assetów (Tripo/Meshy/ElevenLabs) i mediacja
    AppLovin/AdMob wchodzą po MVP jako węzły BYOK z `confirmOverUsd`
    i zgodami UMP, nie jako fundament.
13. **Dwa dokumenty Studio PRO = jeden szkielet aplikacji.**
    Pierwszy daje moduły `core/`+`feature/`, schematy JSON, Filament,
    haptykę i szablon „Człowiek Roku"; wariant QD dokłada bazę wiedzy
    narracyjnej, agentów MCP w aplikacji, Oboe, Tink, AI packs
    i bramkę Play AI policy. Nie budujemy dwóch aplikacji ani dwóch
    orkiestratorów: agenci QD to te same 3–6 ról OMNI-FORGE
    z nazwami domenowymi (narracja, kamera, dubbing, SFX, tech-art,
    QA/policy), a LangGraph/CrewAI zostaje adapterem po MVP.
14. **Baza wiedzy QD = szablon narracyjny i walidatory JSON IR,
    nie obietnica skali Detroit.** DAG ze zmiennymi stanu, audyt
    ślepych uliczek, niewidoczne wybory, QTE fail-forward (porażka
    prowadzi dalej, nie game over), gramatyka ujęć PopCorn, budżety
    PBR/ORM i macierz lokalizacji wchodzą jako reguły walidacji
    i szablony rozdziału — najpierw dla vertical slice „Człowieka
    Roku". Liczby QD (2 000 stron, 61 outcomes finału, 64 kamery
    mocap, 25 MB/postaci i 100–150 MB VRAM) to referencje
    historyczne z dokumentu, nie limity ani cele MVP.
15. **Tor lokalny: llama.cpp CPU + KleidiAI; bezpieczeństwo
    w bramce wydania.** Zgodnie z QD i rejestrem Chat+ domyślna
    inferencja to GGUF na CPU (KleidiAI), bo Vulkan/NPU na Androidzie
    bywa niestabilny (DeviceLost/OOM, kolizja `libLiteRtDispatch`);
    LiteRT-LM/QNN/TPU tylko opcjonalnie po teście urządzenia
    i device-targetingu. Do MVP/bramki wydania wchodzą z QD:
    walidator GGUF SHA-256 (szablony Jinja2 = ryzyko kodu),
    DataStore+Tink zamiast EncryptedSharedPreferences, Oboe do
    podglądu audio, Play AI policy (oznaczenie AI, zgłaszanie
    w aplikacji, filtry, log audytu) i AI packs wyłącznie z wagami.
    Audio2Face-3D, companion GPU i UE Interchange — po MVP, BYOL.

## 3. Co odrzucamy jako warunek startu (i dlaczego)

| Element | Powód odrzucenia na start | Status |
|---|---|---|
| UE 5.8 + farma GPU (RunPod/AWS) | Koszt, stacja robocza, binarne assety, MCP eksperymentalny; AAA to budżet/zespół/QA, nie silnik | Adapter opcjonalny po MVP |
| Płatne API: ElevenLabs, Meshy/Tripo/Rodin, Stable Audio, 3D AI Studio | Koszt per generacja i zależność od cenników; darmowe zamienniki lokalne istnieją (Chatterbox, Qwen3-TTS, TRELLIS.2 na własnym GPU) | BYOK/BYOL po bramce `confirmOverUsd` |
| Wwise (licencja wg skali) | Middleware AAA; na start natywny mikser + Steam Audio Apache-2.0 | Opcjonalnie Tier 3–4 |
| Hunyuan3D | Licencja wyłącza UE/UK/Koreę Płd. — niedostępny legalnie w Polsce | Zablokowany w `compliance_eu` |
| XTTS-v2 (CPML), Fish Audio S2-Pro (Research) | Niekomercyjne / płatna licencja | Zablokowane w eksporcie komercyjnym |
| World models, Genesis/Newton, SIMA 2, meta-adaptery, `exe2code` | Zamknięte/badawcze, GPU desktop/H100, brak pokrycia w rejestrze | Poza zakresem; co najwyżej inspiracja |
| 175 ról / 42 agentów jako system | Taksonomia, nie działający system; aktywnych 3–6 ról na zadanie | Rejestr nazw, nie runtime |
| Własny silnik Vulkan 1.4 (wavefront, ray query, mesh shading) | Drugi silnik obok Godota; fragmentacja sterowników, lata pracy; Godot już ma Vulkan Mobile i fallback GLES | Poza zakresem; optymalizacje przez Godota |
| T-MAC/BitNet, TurboQuant, HiRadix, DejaVu, CUDA→Vulkan | Brak modeli/ekosystemu w rejestrze; liczby symulacyjne; CUDA nie istnieje na Androidzie | Eksperyment po MVP z pomiarami |
| Węzeł Blackwell RTX PRO 6000 | Sprzęt za dziesiątki tys. USD; sprzeczny ze startem 0 zł | Adapter zdalny opcjonalny, jak farma GPU |
| Hub D2C 92% | Model biznesowy wymagający podmiotu, VAT, zwrotów, wsparcia | Decyzja biznesowa po produkcie |
| Eksporter Unity 6 / UE 5.9 + Cloud Forge | Licencje i tantiemy UE 5% >1 mln USD, Sekcja 18 EULA do weryfikacji prawnej, próg Unity Personal 200 tys. USD; Godot MIT wystarcza na MVP | Adaptery BYOL po MVP, na koncie użytkownika |
| Osobny Sandbox Preview Runtime | Drugi silnik podglądu obok Godot embed; zgodność DCL zapewnia deklaratywny JSON IR w Godocie | Odrzucony; podgląd = Godot embed |
| Gemini Nano jako jedyne lokalne AI | Tylko wybrane urządzenia, zimne wywołanie do minuty, UNAVAILABLE/BUSY; GGUF z Chat+ działa szerzej i offline | Opcjonalny akcelerator po wykryciu urządzenia |
| Audio2Face-3D + companion GPU / UE Interchange (QD) | Wymaga GPU NVIDIA ≥4,4 GiB VRAM i stacji roboczej; lip-sync prototypowy robi TTS + fonemy lokalnie | Adapter BYOL po MVP, przy vertical slice narracyjnym |
| LiteRT-LM / NPU (QNN/TPU) jako fundament (QD) | Kolizja `libLiteRtDispatch_*.so`, fragmentacja SoC; KleidiAI CPU działa wszędzie | Opcjonalny akcelerator po teście urządzenia |
| Mediacja AppLovin/AdMob + płatne API assetów na start | Konta, zgody UMP/CMP, koszty per generacja; monetyzacja Gra-dla-par (AdMob+UMP) już istnieje jako wzorzec | Węzły BYOK po MVP z `confirmOverUsd` |

Koszt cyklu ze Studio PRO (Tier 2: 27–42 USD, Tier 4: 316–483 USD)
to koszt ścieżki płatnej. Ścieżka startowa MVP ma kosztować **0 zł**:
Godot MIT, lokalny LLM GGUF, placeholdery, TTS lokalny po intake,
eksport Android/Web, CI na publicznym repo.

## 4. Ryzyka i rzeczy do weryfikacji

1. **Wersje narzędzi niezweryfikowane buildem i sprzeczne między
   dokumentami.** Studio PRO: AGP 9.2.1, Kotlin 2.3.10, Compose BOM
   2026.11.01, Filament 1.82.0, OpenUSD v26.11.1. OMEGA-X: AGP 9.0.0,
   Gradle 9.1.0, compileSdk/targetSdk 37, minSdk 29. Wariant QD:
   AGP 8.5.1+, compileSdk/targetSdk 36, minSdk 28, datastore-tink
   1.3.0. Rozstrzygnięcie:
   żadna wersja nie wchodzi do `libs.versions.toml` z dokumentu —
   wybieramy najnowszy zestaw, który przejdzie czysty build
   z potwierdzeniem w Maven, a compileSdk/targetSdk podnosimy do 37
   dopiero, gdy toolchain i zależności (Godot embed, llama.cpp,
   Filament) zbudują się i przejdą testy 16 KB. Wersje pomocnicze
   (room/workManager/ktor/serialization) Studio PRO samo oznacza
   jako przykładowe.
2. **16 KB strony i FGS to realne bramki Google Play** (termin
   1 lutego 2027 r., limit 6 h) — wchodzą do CI od pierwszego buildu
   z kodem natywnym (llama.cpp, Godot embed, Filament), nie na końcu.
3. **Osadzenie Godota w APK** (rozmiar, .so 16 KB, cykl życia
   aktywności) to największe ryzyko techniczne MVP; alternatywą jest
   eksport osobnej gry i podgląd w aplikacji. Prototyp rozstrzyga.
4. **Licencje audio/3D**: Wwise i Stable Audio komercyjne warunkowo
   (przychód, skala), ElevenLabs od planu płatnego, Meshy Free =
   CC BY 4.0, TRELLIS.2 MIT ale GPU serwerowe, Audio2Face MIT ale
   integracja z Godotem to osobny projekt. Każdy komponent: intake
   i weryfikacja LICENSE w pliku przed użyciem.
5. **Klonowanie głosu** wymaga pisemnej zgody niezależnie od
   regulaminu TTS; schemat `legal_consent_record` jest obowiązkowy,
   a głosy postaci szablonu nie mogą pochodzić od osób bez zgody.
6. **Benchmarki i liczby z dokumentów** (56,6% agentów, 98,7%
   routingu, koszty API, daty wydań, przyspieszenia Chimera-X3D
   2,63×/3,94×, 85% rzadkości MLP, 5,33× TurboQuant, −69,2% pasma
   wavefront, budżety termiczne SoC) traktujemy jako twierdzenia
   i wyniki symulacji dokumentów, nie zweryfikowane fakty; decyzje
   techniczne opieramy na własnych pomiarach prototypu (Perfetto
   na docelowym telefonie, nie OMEGA-Sim).
7. **Szablon „Człowiek Roku"** zawiera dane osobowe i prawne —
   w publicznym repo tylko struktura; treść w repo prywatnym albo
   lokalnie, do decyzji Andrzeja. Publikacja gry opartej o prawdziwe
   osoby wymaga osobnej oceny prawnej (dobra osobiste, RODO) przed
   jakimkolwiek wydaniem.
8. **Liczby i wersje szóstego dokumentu (QD)** — skala Detroit
   (2 000 stron, 61 outcomes), budżety VRAM 25/100–150 MB, progi
   FMOD/Wwise, kalkulator Unity vs UE5, daty API 36 / 16 KB i wersja
   datastore-tink traktujemy jak pozostałe twierdzenia dokumentów:
   referencje do weryfikacji u źródła i czystym buildem, nie limity
   projektowe. Bezpieczne niezależnie od nich: DAG + walidator,
   QTE fail-forward, KleidiAI CPU, walidator GGUF, Tink, oznaczenie
   i zgłaszanie treści AI.
9. **Twierdzenia licencyjne piątego dokumentu** (EULA UE 5.9
   z 10.12.2026: publiczne forki, seats 10 mln USD, agenci AI;
   ceny CI/API; daty Billing/API 36; progi testerów) traktujemy
   jak pozostałe liczby dokumentów: do weryfikacji u źródła przed
   użyciem. Bezpieczne założenia niezależne od nich: BYOL, brak
   pobierania kodu natywnego (DCL), JSON IR deklaratywny, zgody
   UMP przed SDK reklam, Billing w aktualnej wersji przy publikacji.

## 5. Miejsce „Człowieka Roku"

Szablon narracyjny Tier późniejszego, nie MVP. Jego wartość dla
całości jest konkretna: wymusza na Game Builderze rzeczy, których
prosta gra zręcznościowa nie wymusi — graf 70 rozdziałów bez ślepych
uliczek, ponad 50 kart postaci, QTE z dostępnością, haptykę serca,
normalizację polskiego dubbingu, menu ustawień z dostępnością,
moduł post-game i DLC. Dlatego:

- **MVP** dowodzi pętli na małej grze 2D/małym 3D (Tier 1–2, Godot);
- **potem** szablon wchodzi jako projekt weryfikacyjny narracji:
  najpierw jeden rozdział jako vertical slice w Godocie (graf, QTE,
  haptyka, TTS lokalny, flowchart), dopiero po zaliczeniu bramek
  kolejne akty;
- Tier 4/UE 5.8 dla tego tytułu to decyzja po vertical slice,
  z budżetem i licencjami na stole, nie założenie startowe.

## 6. Plan MVP punkt po punkcie (jedna całość)

1. **Intake i licencje**: 4 permisywne repo OMNI-FORGE
   (everything-game-dev-code, awesome-gamedev-agent-skills, OpenGame,
   GameFactory-3A) + weryfikacja LICENSE walkera; audio lokalne
   (Chatterbox, Qwen3-TTS, Kokoro) i Steam Audio — intake przed
   użyciem. WASD-Engine tylko wzorzec, zapora IPC/MCP.
2. **Szkielet aplikacji**: monorepo Studio PRO (oba warianty)
   zawężone do MVP — `app/`, `core-model`, `core-database`,
   `core-designsystem`, `core-datastore-tink`, `core-policy`,
   `feature-dashboard`, `feature-ai-director`; wersje Gradle/Compose
   rozstrzygnięte czystym buildem (sprzeczność AGP 8.5.1+ vs 9.0.0
   vs 9.2.1, SDK 36 vs 37),
   CI 16 KB (verify_16kb_alignment) od startu, alokator świadomy
   strony w kodzie natywnym.
3. **Lokalny LLM i role**: rdzeń Chat+ (NewGPT/llama.cpp/llmedge,
   GGUF mmap 16 KB, tor CPU KleidiAI domyślny, walidator GGUF
   SHA-256 przed wczytaniem modelu), gramatyki JSON na wyjściu
   agenta (wzorzec
   XGrammar-2), 3–6 ról, router skilli tylko Godot+web z własnymi
   pomiarami, bramki HITL i `confirmOverUsd`, dziennik sesji,
   ADPF/termika i Perfetto od pierwszego prototypu.
4. **GDD, schematy i JSON IR**: 16-sekcyjne GDD generowane do
   schematów JSON Studio PRO; **specyfikacja JSON IR** (sceny, Mind
   Map, węzły, fizyka, ekonomia, reklamy) jako wspólny format
   edytora/agentów/eksporterów; walidator grafu narracji (BFS)
   i ekonomii; Kreator Gier (archetyp + styl) tworzący JSON IR;
   baza wiedzy QD jako szablon narracyjny (DAG, niewidoczne wybory,
   QTE fail-forward, gramatyka PopCorn, budżety ORM) w walidatorach.
5. **Pętla produkcji Godot (Tryb 0) + no-code**: eksporter
   JSON IR → sceny Godota, Mind Map i Smart Assets edytujące
   JSON IR, placeholder-first, edycja scen tekstowych, headless
   walidacja projektu, playtest botów skryptowych, naprawy w pętli
   z dziennikiem.
6. **Podgląd i uruchomienie na telefonie (Sandbox Preview)**:
   prototyp osadzenia Godota jako interpretera JSON IR zgodnego
   z DCL vs eksport osobnej gry, w tym eksport testowego APK
   na urządzeniu;
   Filament tylko, jeśli wygra podgląd glTF; KTX2/ASTC w potoku
   assetów; sesja termiczna Perfetto/ADPF jako bramka. Haptyka
   i settings-architect z dostępnością.
7. **Szablony i eksport**: 3–5 szablonów Tier 1–2, eksport
   Android/Web, paczka `.oxg` z manifestem i provenance, bramka
   wydania (placeholdery, licencje, 16 KB, FGS) oraz bramka Play AI
   policy z QD (oznaczenie treści AI, zgłaszanie w aplikacji,
   filtry, log audytu promptów).
8. **Audio lokalne**: normalizacja PL, TTS lokalny po intake, zgody
   głosowe w schemacie, podgląd Oboe, mikser natywny/Steam Audio.
9. **Vertical slice „Człowiek Roku"**: jeden rozdział w Godocie —
   graf, QTE, haptyka serca, flowchart, dubbing lokalny; treść
   szablonu poza publicznym repo.
10. **Adaptery i eksperymenty po MVP**: drugi silnik web,
    Blender/GIMP za zaporą IPC, eksporter JSON IR → Unity 6 i
    UE 5.8/5.9 + Cloud Forge BYOL (po weryfikacji EULA/Sekcji 18
    u źródła i opinii prawnej), węzły monetyzacji AppLovin/AdMob
    + UMP i Billing, Gemini Nano jako akcelerator na obsługiwanych
    urządzeniach, płatne API BYOK, orkiestrator LangGraph/CrewAI
    na stacji GPU, Wwise, węzeł zdalny Blackwell, Audio2Face-3D/
    companion GPU i UE Interchange (QD), LiteRT-LM/NPU po teście
    urządzenia; eksperymenty
    natywne OMEGA-X (T-MAC/BitNet, TurboQuant, HiRadix, LiteRT/QNN,
    SME2) tylko z bramką poprawności i pomiarami na urządzeniu —
    każdy osobną decyzją z budżetem i intake.

**Kryterium sukcesu MVP**: jedna kompletna, grywalna gra 2D/małe 3D
zbudowana w pętli Game Buildera na Godocie z lokalnym LLM,
wyeksportowana na Androida i web jako `.oxg`, z GDD, bramkami,
provenance i playtestem — koszt 0 zł. Dopiero potem vertical slice
narracyjny i adaptery AAA.
