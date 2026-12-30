# Game Builder — scalenie trzech dokumentów w jedną całość

Data: 2026-12-30. Dokumenty źródłowe w repozytorium Chat-:

- `docs/OMEGA-GENESIS-2027.md` + `docs/OMEGA-GENESIS-ANALIZA.md`
- `docs/OMNI-FORGE.md` + `docs/OMNI-FORGE-ANALIZA.md`
- `docs/GAME-BUILDER-STUDIO-PRO.md` (szablon „Człowiek Roku" ujęty
  strukturalnie; treść osobista poza publicznym repo)

Odniesienia: rejestr `docs/COMPONENTS.md` (235 pozycji),
`docs/ANALIZA_WSZYSTKICH_REPO.md` (774 repo), `docs/ANALIZA_RYNKU.md`,
`intake/` (22 paczki).

## Werdykt w jednym zdaniu

Trzy dokumenty opisują **jeden produkt na trzech poziomach**:
OMEGA-GENESIS to wizja (mobilny klient, paczka `.oxg`, offline),
OMNI-FORGE to dyscyplina produkcji (role, GDD, bramki, router,
walidatory, zapora licencyjna), a Game Builder Studio PRO to konkretna
aplikacja Android, która to realizuje (moduły `core/` + `feature/`,
Filament, osadzony Godot, orkiestrator, schematy JSON, CI 16 KB) —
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

Zasada scalenia z OMNI-FORGE obowiązuje też tutaj: **jeden właściciel
każdej funkcji**. Wizja nie pisze kodu, dyscyplina nie udaje silnika,
aplikacja nie obiecuje AAA.

## 2. Jedna architektura docelowa

```
Chat+ (Android, Kotlin/Compose) — jedna aplikacja
├── Rdzeń czatu i LLM lokalnego (z rejestru: NewGPT, llama.cpp/GGUF,
│   llmedge, Llamatik, localmind, hermes-mobile) — reżyser i agenci
│   działają na modelu lokalnym, klucze tylko w backendzie/env
├── Moduł Game Builder (feature/ ze Studio PRO, zawężone do MVP):
│   ├── dashboard projektów + wybór Tier (start: Tier 1–2 Godot)
│   ├── ai-director: czat z rolami (3–6 aktywnych), bramki HITL,
│   │   confirmOverUsd, placeholder-first (OMNI-FORGE)
│   ├── narrative-flowchart: graf rozdziałów/wyborów + walidator
│   │   osiągalności (BFS, brak ślepych uliczek) — wspólny z OMEGA
│   ├── asset studio: podgląd glTF w Filamencie, walidatory assetów;
│   │   generatory 3D tylko jako opcjonalne adaptery po intake
│   ├── dubbing-lab: normalizacja PL → TTS lokalny (Chatterbox MIT /
│   │   Qwen3-TTS Apache-2.0 po intake) → zgody głosowe w schemacie
│   ├── settings-architect + haptics: menu gry, dostępność, haptyka
│   └── build-deploy: eksport Godot Android/Web, paczka .oxg,
│       weryfikacja 16 KB ELF, bramka wydania i provenance
├── Silnik produkcyjny: Godot 4 (MIT), sceny tekstowe, MCP Tryb 0
│   (edycja plików), osadzony podgląd/uruchamianie na telefonie
├── Dyscyplina produkcji (OMNI-FORGE): router skilli tylko Godot+web,
│   16-sekcyjne GDD, bramki, dziennik sesji, zapora licencyjna IPC/MCP
├── Kontrakty: schematy JSON (project_manifest, chapter_script,
│   character_bible, audio_event_manifest, legal_consent_record)
│   + manifest .oxg (ZIP + SHA-256 + provenance/C2PA)
└── Adaptery opcjonalne (po MVP, BYOL, koszt po stronie użytkownika):
    UE 5.8 przez MCP, Blender/GIMP za zaporą IPC, płatne API 3D/TTS/SFX,
    Wwise/FMOD, orkiestrator LangGraph/CrewAI na stacji GPU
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
| Hub D2C 92% | Model biznesowy wymagający podmiotu, VAT, zwrotów, wsparcia | Decyzja biznesowa po produkcie |

Koszt cyklu ze Studio PRO (Tier 2: 27–42 USD, Tier 4: 316–483 USD)
to koszt ścieżki płatnej. Ścieżka startowa MVP ma kosztować **0 zł**:
Godot MIT, lokalny LLM GGUF, placeholdery, TTS lokalny po intake,
eksport Android/Web, CI na publicznym repo.

## 4. Ryzyka i rzeczy do weryfikacji

1. **Wersje narzędzi niezweryfikowane buildem.** AGP 9.2.1, Kotlin
   2.3.10, Compose BOM 2026.11.01, Filament 1.82.0, OpenUSD v26.11.1,
   UE 5.8 MCP — dokument podaje je jako stan końca 2026 r.; przed
   wpisaniem do `libs.versions.toml` trzeba je potwierdzić w Maven
   i czystym buildzie, inaczej monorepo nie wstanie. Wersje
   pomocnicze (room/workManager/ktor/serialization) dokument sam
   oznacza jako przykładowe.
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
   routingu, koszty API, daty wydań) traktujemy jako twierdzenia
   dokumentów, nie zweryfikowane fakty; decyzje techniczne opieramy
   na własnych pomiarach prototypu.
7. **Szablon „Człowiek Roku"** zawiera dane osobowe i prawne —
   w publicznym repo tylko struktura; treść w repo prywatnym albo
   lokalnie, do decyzji Andrzeja. Publikacja gry opartej o prawdziwe
   osoby wymaga osobnej oceny prawnej (dobra osobiste, RODO) przed
   jakimkolwiek wydaniem.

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
2. **Szkielet aplikacji**: monorepo Studio PRO zawężone do MVP —
   `app/`, `core-model`, `core-database`, `core-designsystem`,
   `feature-dashboard`, `feature-ai-director`; wersje Gradle/Compose
   zweryfikowane czystym buildem, CI 16 KB od startu.
3. **Lokalny LLM i role**: rdzeń Chat+ (NewGPT/llama.cpp/llmedge),
   3–6 ról, router skilli tylko Godot+web z własnymi pomiarami,
   bramki HITL i `confirmOverUsd`, dziennik sesji.
4. **GDD i schematy**: 16-sekcyjne GDD generowane do schematów JSON
   Studio PRO; walidator grafu narracji (BFS) i ekonomii.
5. **Pętla produkcji Godot (Tryb 0)**: placeholder-first, edycja scen
   tekstowych, headless walidacja projektu, playtest botów
   skryptowych, naprawy w pętli z dziennikiem.
6. **Podgląd i uruchomienie na telefonie**: prototyp osadzenia Godota
   vs eksport osobnej gry; Filament tylko, jeśli wygra podgląd glTF.
   Haptyka i settings-architect z dostępnością.
7. **Szablony i eksport**: 3–5 szablonów Tier 1–2, eksport
   Android/Web, paczka `.oxg` z manifestem i provenance, bramka
   wydania (placeholdery, licencje, 16 KB, FGS).
8. **Audio lokalne**: normalizacja PL, TTS lokalny po intake, zgody
   głosowe w schemacie, mikser natywny/Steam Audio.
9. **Vertical slice „Człowiek Roku"**: jeden rozdział w Godocie —
   graf, QTE, haptyka serca, flowchart, dubbing lokalny; treść
   szablonu poza publicznym repo.
10. **Adaptery opcjonalne po MVP**: drugi silnik web, Blender/GIMP za
    zaporą IPC, UE 5.8 MCP, płatne API BYOK, orkiestrator
    LangGraph/CrewAI na stacji GPU, Wwise — każdy osobną decyzją
    z budżetem i intake.

**Kryterium sukcesu MVP**: jedna kompletna, grywalna gra 2D/małe 3D
zbudowana w pętli Game Buildera na Godocie z lokalnym LLM,
wyeksportowana na Androida i web jako `.oxg`, z GDD, bramkami,
provenance i playtestem — koszt 0 zł. Dopiero potem vertical slice
narracyjny i adaptery AAA.
