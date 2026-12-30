# OMNI-FORGE — analiza krytyczna, scalenie z OMEGA-GENESIS i plan MVP

Data: 2026-12-30. Dokument źródłowy: `docs/OMNI-FORGE.md` (treść przesłana przez Andrzeja, rozpisana w repo). Odniesienia: `docs/COMPONENTS.md` (rejestr 235 pozycji), `intake/` (22 paczki), `docs/ANALIZA_RYNKU.md`, `docs/ANALIZA_WSZYSTKICH_REPO.md` (774 repo), `docs/OMEGA-GENESIS-2027.md` i `docs/OMEGA-GENESIS-ANALIZA.md`.

## Werdykt w jednym zdaniu

OMNI-FORGE jest wartościowy jako **architektura warstw i dyscyplina pracy agenta nad jednym silnikiem na raz (najpierw Godot)**, a nie jako obietnica obsługi „wszystkich silników w historii”: realne MVP to router skilli + GDD/bramki + placeholder-first + walidatory + playtest w pętli dla Godota i weba, z lokalnym LLM z Chat+; reszta (meta-adaptery zero-shot, Z3/TLA+ dla całej gry, Genesis/Newton, world models, SIMA 2) to warstwa badawczo-marketingowa bez pokrycia w naszym rejestrze i bez niezależnych pomiarów.

## 1. Co realne z naszych komponentów

| Element dokumentu | Pokrycie w rejestrze/intake | Ocena |
|---|---|---|
| Router skilli, kompresja kontekstu, progressive disclosure | Brak tych 6 repo w rejestrze 235 ani w intake — trzeba dopiero dodać intake everything-game-dev-code (MIT) i awesome-gamedev-agent-skills (Apache-2.0) i zweryfikować licencje w plikach | **Realne i tanie**: to pliki Markdown/reguły, nie silnik. Najwyższy zwrot z inwestycji w całym dokumencie |
| Role agentów, izolacja silników, confirmOverUsd, .provenance.json | paulaai2 (kontrakt czatu), Ai-game-factory (katalog MCP/traceability, po audycie FLOOT), ai-game-builder tylko moduł provenance | **Realne jako konwencje i formaty**; 42 role to taksonomia — aktywnych 3–6 na zadanie, jak w OMEGA-GENESIS |
| 16-sekcyjne GDD, bramki, CHANGE-BRIEF, walidatory Blendera/ruchu | walker/godogen brak w rejestrze; Blender/GIMP jako narzędzia zewnętrzne GPL przez pliki/MCP (ANALIZA_RYNKU) | **Realne po intake i weryfikacji LICENSE walkera**; walidatory to skrypty Pythona do uruchomienia headless, nie magia |
| Silnik docelowy MVP | Godot 4.8 MIT (werdykt ANALIZA_RYNKU), sceny tekstowe .tscn/.tres — Tryb 0 z dokumentu jest tu trafny | **Realne**: edycja plików + headless CLI + eksport Android/Web/PC. To jedyny silnik, który dowieziemy kompletny |
| Lokalny LLM jako reżyser/koder | NewGPT (prio 5), llama.cpp MIT, llmedge Apache-2.0, Llamatik MIT, localmind, hermes-mobile; modele z intake: granite-4.0, gemma, DeepSeek-R1 destylaty | **Realne dla zadań Tier 0–1**; mały model lokalny nie napisze gry AAA — rola: szkielety, dialogi, NPC, naprawy pod nadzorem |
| MCP: OMEGA-MCP-Server, mobile-mcp, mcpo, mcp-coding-agent | W rejestrze, prio 4–5 | **Realne jako mostki narzędziowe**, z adaptacyjnym Trybem 0/1/2 z dokumentu — to dobra, empirycznie uzasadniona zasada |
| Szablony szybkiego startu, publikacja web/minigry | OpenGame brak w rejestrze; w rejestrze m.in. pocketpal-ai i inne jako referencja | **Warunkowo realne po intake OpenGame (Apache-2.0)**; 18 kanałów publikacji to integracje z cudzymi platformami, każda osobny koszt utrzymania |
| Adaptery silników GameFactory-3A | Ai-game-factory/ai-game-builder w rejestrze to inne projekty niż GameFactory-3A (OpenDCAI) — nie mylić nazw | **Po intake**: adapter Godot/Three.js/Blender może się przydać; UE5/Unity tylko BYOL na maszynie z licencją |
| Provenance / AI Asset Ledger / bramka prawna | ai-game-builder moduł provenance, własny manifest .provenance.json | **Realne i potrzebne** (Steam/EU AI Act/Google Play), terminy i progi z dokumentu zweryfikować prawnie przed publikacją |
| Retro Tier 2 / reimplementacje Tier 3 | Brak w rejestrze jako komponenty; libretro/romdev to osobne ekosystemy GPL | **Realne jako osobne, opcjonalne profile eksportu za zaporą IPC**, nie jako rdzeń. Wartość dla Andrzeja: niska wobec Godota/Androida |
| Omni-IR: glTF + Slang | glTF to standard wymiany assetów; Slang/MaterialX/OpenUSD brak w rejestrze | **Częściowo realne**: glTF jako format assetów tak; pełny Omni-IR „napisz raz, kompiluj wszędzie” — nie (patrz §2) |

## 2. Co marketing / niezweryfikowane

1. **„Wszystkie silniki w historii”** — matryca Tier 1–5 jest klasyfikacją, nie implementacją. Każdy adapter to osobny projekt utrzymywany przy każdej wersji silnika; dokument sam przyznaje barierę NDA konsol i brak źródeł silników zamkniętych. Uczciwy zakres: 1 silnik produkcyjny (Godot), 1–2 referencyjne (Three.js/Phaser web), reszta jako profile dokumentacyjne.
2. **Benchmarki wewnętrzne**: 98,7% routingu skilli (test autorów, oceniany przez modele, bez live edytorów), porównanie MCP Godot vs Unreal (publikacja dostawcy narzędzi, 12 zadań, bez Unity), GameBench/CEGame-Bench (39,1% najlepszego modelu — to dowód przeciwko autonomii, nie za nią), Genesis 43 mln FPS (deklaracja twórców; niezależny test na innym sprzęcie), RSIGame/Dust 9B (pojedyncze badania). Dokument uczciwie zaznacza część ograniczeń, ale wnioski buduje tak, jakby ich nie było. Traktować jako hipotezy do własnych pomiarów na naszym zestawie zadań.
3. **Meta-adaptery zero-shot**: indeksacja AST (Tree-sitter/libclang → SQLite+FTS5) jest realną techniką i przyda się do nawigacji po cudzym kodzie; natomiast automatyczna synteza działającego serwera MCP + SKILL.md + testów dla nieznanego silnika, a zwłaszcza **exe2code** (odtwarzanie mechanik z binariów .exe/.apk), to obietnica bez dowodu. Dekompilacja cudzych gier to też ryzyko prawne (warunki licencji, zabezpieczenia), nie tylko techniczne.
4. **Z3/TLA+ „zero soft-locków”**: jak w analizie OMEGA-GENESIS — osiągalność grafu dialogów i proste niezmienniki ekonomii da się sprawdzać (BFS/Z3 na małych modelach); nie dowodzi to braku soft-locków fizyki, streamingu ani błędów kodu. TLA+ wymaga, by kod odzwierciedlał model — generowanie szkieletów ze specyfikacji nie zamyka tej luki automatycznie. Uczciwy zakres: walidator grafów + testy ekonomii + playtesty botów.
5. **Genesis/Newton**: silniki fizyki GPU do treningu RL/robotyki, wymagające GPU klasy desktop/serwer; nie działają na telefonie Andrzeja i nie kalibrują „game feel” Godota bez osobnego mostka i funkcji celu, której nikt nie zdefiniował. Poza MVP i poza budżetem 0 zł.
6. **World models (Genie 3, Marble, Matrix-Game, WHAM-RT) i SIMA 2/Game-TARS/NitroGen**: zamknięte lub badawcze, GPU H100/B200, brak licencji komercyjnych do naszego użycia; dokument sam cytuje rozpad spójności i pułap autonomii. Do prototypowania koncepcji co najwyżej referencja, nie komponent.
7. **WASI 0.3/WIT jako warstwa logiki**: jak w OMEGA-GENESIS — wielowątkowość WASI nieprodukcyjna, przeglądarki bez Component Modelu. Determinizm logiki osiągniemy prościej: czysta domena w GDScript/Kotlinie + testy, bez WASM.
8. **Liczby i daty 2026**: wersje silników (Godot 4.8, UE 5.9, Unity 6.7), ceny VCS, statystyki Steam AI, terminy AI Act — dokument nie podaje źródeł sprawdzalnych w repo; część to prognozy podane jako fakty. Przed użyciem na zewnątrz weryfikacja źródło po źródło.
9. **Ekonomika**: model projekcyjny, nie audyt faktur (dokument to przyznaje). Placeholder-first i confirmOverUsd to dobre zasady; procenty oszczędności bez naszego pomiaru nic nie znaczą.

## 3. Licencje sześciu repo fuzji

- **everything-game-dev-code (MIT), awesome-gamedev-agent-skills (Apache-2.0), OpenGame (Apache-2.0), GameFactory-3A (Apache-2.0)** — permisywne wg dokumentu, ale **żadnego z nich nie ma jeszcze w naszym rejestrze ani intake**: przed włączeniem zweryfikować LICENSE w pliku, NOTICE i składniki cudze (szablony, assety, modele), jak przy każdej paczce. Apache-2.0 wymaga zachowania notyfikacji.
- **walker** — LICENSE.md 1 077 B niezweryfikowana; rozmiar typowy dla MIT to nie dowód. **Do czasu weryfikacji treści: nie kopiować kodu**, co najwyżej inspirować się strukturą GDD własną implementacją. walker-jumpman bez licencji — nie kopiować.
- **WASD-Engine (GPL-3.0-only)** — zapora IPC/MCP z dokumentu jest poprawną zasadą i zgodna z naszą regułą: GPL tylko jako zewnętrzny proces/narzędzie, nigdy linkowanie do rdzenia MIT/Apache ani do APK. „Rebase na MIT upstream dsh” wymaga audytu, które części są naprawdę upstream, a które dopisane w forku GPL — bez tego audytu nie bierzemy kodu, bierzemy wzorzec (Cordis jako pomysł na szwy, worktrees, dziennik JSONL) i implementujemy własny.
- Blender/GIMP/SuperCollider/libretro/reimplementacje Tier 3 (GPL) — ta sama zapora: narzędzia zewnętrzne, wymiana plików, zero kodu w produkcie.
- Silniki komercyjne (Unity, UE, Construct, Clickteam, Roblox) i konsole — BYOL, na maszynie i licencji użytkownika; Chat+ nie dystrybuuje ich SDK.

## 4. OMNI-FORGE vs OMEGA-GENESIS: jeden projekt, nie dwa

Oba dokumenty opisują ten sam produkt z dwóch stron i **należy je scalić w jeden Game Builder**, inaczej zbudujemy dwa konkurujące szkielety:

- **OMEGA-GENESIS** wnosi: mobilny klient i runtime (Chat+ Android, lokalny GGUF), kartridż .oxg offline, ekonomię D2C, foto→poziom, audio MIT/Apache, zgodność AI Act/C2PA.
- **OMNI-FORGE** wnosi: dyscyplinę produkcji (role, reguły izolacji silników, GDD 16 sekcji, bramki, placeholder-first, confirmOverUsd), router skilli i adaptacyjne MCP Tryb 0/1/2, walidatory assetów, provenance ledger, zaporę licencyjną IPC.
- **Wspólne i do ujednolicenia**: jeden silnik produkcyjny (Godot), jeden format paczki (.oxg = eksport Godot + manifest + provenance), jeden walidator grafów zamiast dwóch „formalnych weryfikacji”, jedna taksonomia ról (aktywnych 3–6), jeden rejestr komponentów i intake.
- **Do odrzucenia z obu**: „wszystkie silniki”, AAA open world na telefonie, 175 ról jako system, world models jako runtime, Genesis/Newton, exe2code cudzych binariów, hub D2C przed produktem.
- Nazwa robocza scalonego modułu: **Game Builder w Chat+** (OMEGA-GENESIS = wizja produktowa, OMNI-FORGE = architektura produkcji). Dokumenty źródłowe zostają w repo jako wizje; decyzje wiążące zapisujemy w analizach i rejestrze.

## 5. Plan MVP punkt po punkcie

1. **Intake czterech permisywnych repo fuzji** (everything-game-dev-code, awesome-gamedev-agent-skills, OpenGame, GameFactory-3A) + weryfikacja LICENSE walkera; wpisy do rejestru z decyzją i priorytetem. Bez tego nie kopiujemy ani linijki.
2. **Szkielet Game Buildera w Chat-**: `gamebuilder/` — reguły izolacji silników, rejestr ról (aktywne 3–6), szablon GDD 16 sekcji, bramki G0–G2 w wersji lekkiej, placeholder-first i confirmOverUsd jako zasady w kodzie/dokumentacji.
3. **Router skilli v1**: fingerprint projektu (project.godot), progressive disclosure, kompresja opisów; własny zestaw skilli tylko dla Godota i weba (Three.js/Phaser), z testami triggerów na naszym zestawie promptów — mierzymy sami, nie wierzymy 98,7%.
4. **Pętla produkcji Godot (Tryb 0)**: LLM (lokalny z Chat+ lub BYOK) edytuje .tscn/GDScript, headless walidacja projektu, uruchomienie, logi błędów, naprawa — Game Loop w wersji 3–8 przejść z dziennikiem. Kryterium: grywalny prototyp 2D z tekstu w jednym przebiegu z bramkami.
5. **Walidatory**: graf dialogów/zadań (BFS osiągalności, zero martwych gałęzi), ekonomia (testy niezmienników), assety (rozmiar, format, licencja w .provenance.json). Z3 tylko jeśli prosty walidator nie wystarczy — decyzja po pomiarze.
6. **Szablony i eksport**: 3–5 własnych szablonów (2D arcade, puzzle, karcianka, małe 3D), eksport Android APK + Web, paczka .oxg (eksport + manifest + SHA-256 + provenance) działająca offline.
7. **Playtest botów v1**: skryptowe boty przechodzące poziom (nie SIMA 2), metryki CR/PGF w wersji uproszczonej: start bez crashu, FPS, ukończenie poziomu.
8. **Bramka wydania**: skaner placeholderów i assetów AI, generator opisu Steam/Google Play, etykiety AI w UI, rejestr proweniencji — przed pierwszą publikacją, nie po.
9. **Dopiero potem, warunkowo**: adapter web (Three.js) jako drugi silnik, walidatory Blendera headless, audio Kokoro/Chatterbox po intake, profil retro (jeden system, np. GB Studio/PICO-8) jako eksport opcjonalny.
10. **Poza zakresem do odwołania**: Tier 3/4/5 matrycy, meta-adaptery zero-shot, exe2code, Genesis/Newton, world models, konsole NDA, hub D2C.

Kryterium sukcesu MVP: jedna kompletna, grywalna gra 2D/małe 3D zbudowana w pętli Game Buildera, wyeksportowana na Androida i web, z GDD, bramkami, provenance i playtestem botów — na Godocie, z lokalnym LLM, kosztem 0 zł.
