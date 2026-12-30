# OMEGA-GENESIS 2027 — analiza krytyczna i plan wdrożenia

Data: 2026-12-30. Dokument źródłowy: `docs/OMEGA-GENESIS-2027.md` (treść
przesłana przez Andrzeja, zapisana wiernie). Odniesienia: rejestr
`docs/COMPONENTS.md` (235 pozycji), `intake/` (22 paczki),
`docs/ANALIZA_RYNKU.md`, `docs/ANALIZA_WSZYSTKICH_REPO.md` (774 repo).

## Werdykt w jednym zdaniu

Kierunek jest realny jako **mobilny Game Builder Tier 0–1 na Godocie +
lokalny LLM (llama.cpp/GGUF) + deterministyczny eksport offline**;
nie jest realny w 2027 roku jako „kompilator AAA open world z formalną
weryfikacją, 175 rolami i hubem D2C 92%" — to warstwa marketingowa,
której liczby i terminy nie mają pokrycia w naszym rejestrze komponentów
ani w zweryfikowanym stanie technologii.

## 1. Co da się zbudować z naszych komponentów (realne)

| Element dokumentu | Pokrycie w rejestrze/intake | Ocena |
|---|---|---|
| Lokalny LLM na telefonie (GGUF, NPC, reżyser) | NewGPT (włączyć, prio 5), llama.cpp MIT (prio 5), llmedge Apache-2.0 (prio 5), Llamatik MIT, localmind, hermes-mobile | **Realne** — to rdzeń Chat+; modele 2–8B Q4 mieszczą się w budżecie RAM flagowca |
| Silnik gry / eksport Android+PC+Web | Godot 4.8 MIT (werdykt ANALIZA_RYNKU), eksport Android/Web (WebGL2, WebGPU eksperymentalnie) | **Realne dla Tier 0–1**; Godot nie jest silnikiem AAA open world i nie kompiluje do C++20/Vulkan na życzenie |
| Prototyp z tekstu/foto → grywalny poziom 2D/małe 3D | Godot + szablony scen + LLM generujący GDScript/scenę; DA3-Small/Base (Apache-2.0, patrz §3) jako opcjonalny moduł głębi | **Realne w wersji 2D i małych scen 3D**; „zdjęcie → open world w 30 s" — nie |
| Wieloagentowe studio (role, DAG, weto człowieka) | paulaai2 (kontrakt czatu), AG2 jako własny zamiennik pętli agenta, Ai-game-factory (katalog MCP/traceability, po audycie FLOOT), ai-game-builder tylko moduł provenance, OMEGA-MCP-Server | **Realne jako orkiestracja 3–12 ról**; 175 ról to taksonomia, nie działający system — aktywnych max 6 na zadanie jest sensowne, reszta to rejestr nazw |
| Deterministyczna logika gry, brak softlocków w grafie dialogów | Własny walidator grafu (BFS osiągalności) — prosty, do napisania; Omega-X-Evolution Apache-2.0 selektywnie, ale kod modułów proof_kernel/lean_native **nieaudytowany** (rejestr: prio 2, selektywnie) | **Realne jako testy grafu + playtest botów**; „formalny dowód SMT/Lean dla całej gry" — nie w MVP, koszt i czas rozwiązywania na ARM nieznane |
| Audio: TTS, muzyka, spatial | Kokoro-82M Apache-2.0, Chatterbox MIT, ACE-Step MIT, Steam Audio Apache-2.0 — **żadnego z nich nie ma jeszcze w rejestrze/intake**, trzeba dodać intake i zweryfikować licencje w plikach | **Realne po intake**; Audio2Face MIT — integracja z Godotem to osobny projekt, nie gotowiec |
| Kartridż offline `.oxg` | Własny format kontenera (ZIP + manifest + SHA-256 + C2PA) — do zaprojektowania; eksport Godot PCK/APK/Web jako nośnik | **Realne jako format paczki**; „WASI 0.3 + natywne biblioteki w jednym pliku" — patrz §2 |
| CI/CD GitHub Actions ARM64 | Działa; ceny runnerów z dokumentu wymagają weryfikacji, publiczne repo = darmowe standardowe runnery | **Realne** |
| Provenance / C2PA / AI Act Art. 50 | ai-game-builder moduł provenance, własny manifest; znakowanie C2PA do implementacji | **Realne i potrzebne**; terminy AI Act z dokumentu zweryfikować prawnie przed publikacją |
| TRELLIS.2 (MIT) siatki PBR | Brak w rejestrze; wymaga GPU serwerowego (dokument sam mówi 24 GB VRAM) | **Realne tylko jako backend/CI**, nie na telefonie; licencję i moduły NVIDIA zweryfikować w intake |
| FLUX.2 klein 4B (Apache-2.0) | Intake `flux` dotyczy FLUX.1: schnell Apache-2.0, dev niekomercyjny — **FLUX.2 klein to inny model**, brak intake | Warunkowo realne po osobnym intake; na telefonie 4B model obrazu to ciężki, wolny dodatek, nie „ułamki sekundy" |

## 2. Co jest marketingiem / niezweryfikowane

1. **Liczby rynkowe** (Newzoo $216,9 mld, GDC 55%, Bain, Roblox 28%,
   Genie 3 „60 s", przejęcie World Labs przez AMD za $8,2 mld, MCP jako
   obowiązkowa brama Google Workspace od 1.02.2027, Safari 26/WebGPU
   88,6–89,5%, WASI 0.3 „ratyfikowane w 2026", ceny runnerów, KPI
   250 tys. twórców / 2 mln MAU): dokument nie podaje źródeł możliwych
   do sprawdzenia w repo; część brzmi jak prognozy podane jako fakty
   (zwłaszcza daty 2026/2027 i „hit 2027"). Traktować jako hipotezy
   biznesowe, nie podstawę decyzji technicznych. Przed użyciem na
   zewnątrz — weryfikacja źródło po źródle.
2. **92% D2C / 0% tantiem**: arytmetyka (5% + 3% PSP) jest poprawna
   jako model, ale pomija VAT, zwroty/chargebacki, koszty wsparcia,
   odkrywania gier i zgodności płatniczej. To decyzja biznesowa
   wymagająca podmiotu i operatora płatności, nie funkcja silnika.
3. **Formalna weryfikacja „zero softlocków"**: osiągalność grafu
   dialogów da się dowodzić BFS; nie dowodzi to braku softlocków
   fizyki, ekonomii, streamingu ani błędów kodu. Dokument miesza
   te poziomy. Uczciwy zakres: walidator grafów + testy + playtesty.
4. **WASI 0.3 / WIT / kartridż z kodem natywnym**: wielowątkowość
   WASI nie jest produkcyjna (dokument sam to przyznaje); łączenie
   WASM + bibliotek natywnych ARM/x86 w jednym „kartridżu" odtwarza
   problemy bezpieczeństwa i sklepów (Apple 2.5.2/4.7), które dokument
   wymienia. MVP: eksport Godot (APK/Web/PC), `.oxg` jako paczka
   danych+manifestu, nie nośnik kodu wykonywalnego z sieci.
5. **Budżety RAM/FPS** (6 451 MB, profile Tier, 1 200 draw calls,
   30 s foto→poziom): modelowe, bez pomiarów VmHWM na urządzeniu —
   dokument uczciwie to zaznacza. Nie obiecywać przed prototypem.
6. **175 ról / 16 cutscenek / Audio2Face**: taksonomia produkcyjna,
   nie komponenty. W rejestrze nie ma niczego, co to realizuje;
   budowa od zera to lata pracy zespołu, nie kwartał.
7. **Omega-X-Evolution jako fundament**: rejestr ocenia je prio 2,
   selektywnie, Apache-2.0 (baza ShinkaEvolve), kod modułów
   nieaudytowany. Dokument opiera na nim proof kernel, BFT i WIT —
   bez audytu kodu to zależność od nazw plików, nie od działającego
   oprogramowania. Pierwszy krok: audyt, nie integracja.
8. **„AAA"**: zgodnie z ANALIZA_RYNKU żaden silnik OSS nie daje AAA;
   AAA to budżet, zespół, QA i zawartość. Tier 3 open world na
   telefonie 12 GB przy 60 FPS z HLOD/streamingiem to cel badawczy,
   nie plan na Q3 2027.

## 3. Rozstrzygnięcia licencyjne i sprzeczności z wcześniejszymi decyzjami

1. **Depth-Anything-3**: intake odrzuciło paczkę dla rdzenia Chat+
   (GPU/PyTorch, brak Androida, prio 1), przy czym kod jest Apache-2.0,
   a wagi DA3-Small/Base/Metric/Mono oznaczone Apache 2.0. Dokument
   proponuje DA3-Small/Base Apache-2.0 do Game Buildera.
   **Rozstrzygnięcie: sprzeczności nie ma** — odrzucenie dotyczyło
   czatu GGUF, nie licencji. Dla modułu foto→głębia DA3-Small/Base
   są dopuszczalne po weryfikacji karty konkretnych wag; warianty
   Giant/Nested (CC BY-NC) i niejasny Large-1.1 — zakazane w produkcie
   komercyjnym. Runtime mobilny DA3 nadal nie istnieje w rejestrze —
   to osobny projekt konwersji (ONNX/NCNN), nie gotowiec.
2. **FLUX**: intake FLUX.1 schnell Apache-2.0 / dev niekomercyjny.
   Dokument mówi o FLUX.2 klein 4B Apache-2.0 i 9B/Dev NCL.
   **Rozstrzygnięcie: zasady zgodne** (tylko wariant Apache), ale
   FLUX.2 wymaga osobnego intake z weryfikacją licencji w pliku,
   zanim wejdzie do rejestru.
3. **Hunyuan3D 2.1 (wykluczenie UE), MusicGen Large i DA3-Giant
   (CC BY-NC)**: zgodne z naszą zasadą — nie włączać; zamienniki
   TRELLIS.2 MIT i ACE-Step MIT wymagają intake.
4. **GPL w potoku** (GIMP/darktable/Shotcut/Kdenlive z ANALIZA_RYNKU,
   ComfyUI odrzucone w intake): narzędzia zewnętrzne przez pliki/MCP,
   kodu GPL nie embedować do APK — dokument tego nie rozróżnia,
   nasza zasada zostaje.
5. **Godot MIT** jako silnik zamiast własnego C++20/Vulkan: dokument
   zakłada własny runtime; rejestr i analiza rynku mówią Godot.
   **Rozstrzygnięcie: Godot dla Tier 0–1**; własny runtime tylko jeśli
   prototyp udowodni, że Godot blokuje konkretną funkcję.
6. **Modele katalogu** (DeepSeek-R1 destylaty, Gemma Terms, Granite
   Apache, Falcon warunkowo): zasady z intake obowiązują też dla
   NPC/reżysera w grach — licencja wag per wariant, allowlist SHA.

## 4. Ryzyka

- **Zakres**: dokument łączy silnik, edytor, studio AI, sklep D2C,
  format kartridża i zgodność prawną. Bez cięcia zakresu projekt
  umrze jak większość „kombajnów". MVP musi być jedną rzeczą.
- **Sklepy**: pobieranie kodu/mini-gier (Apple 2.5.2/4.7, Google Play
  polityka AI i UGC) — eksport samodzielnych gier jest bezpieczny,
  katalog gier pobieranych w aplikacji wymaga osobnej analizy prawnej.
- **Prawa autorskie / AI Act / Steam**: provenance i znakowanie to
  przewaga, ale deklaracje z dokumentu (terminy, kary, zasady Steam)
  zweryfikować u źródła przed publikacją; nie kopiować ich do
  materiałów zewnętrznych bez sprawdzenia.
- **Wydajność termiczna telefonu** przy inferencji + renderze:
  rozdzielenie trybu tworzenia i grania (dokument) jest słuszne.
- **Zależność od nieaudytowanego kodu** (Omega-X-Evolution, FLOOT
  w Ai-game-factory): audyt przed integracją, jak w rejestrze.

## 5. Plan wdrożenia punkt po punkcie

### Faza 0 — fundament (Chat+, już w toku)
1. Dokończyć rdzeń Chat+: NewGPT + llama.cpp/llmedge, katalog modeli
   z allowlistą licencji, MCP. Bez tego Game Builder nie ma reżysera AI.
2. Intake brakujących komponentów z dokumentu: TRELLIS.2, ACE-Step,
   Kokoro-82M, Chatterbox, Steam Audio, FLUX.2 klein 4B, DA3-Small
   (wagi) — licencja w pliku, decyzja, priorytet, zapis w rejestrze.
3. Audyt kodu Omega-X-Evolution (moduły proof/swarm/native_llama):
   co działa, co jest nazwą pliku; wynik dopisać do rejestru.

### Faza 1 — MVP Game Builder Tier 0 (osobny moduł, nie rdzeń czatu)
4. Szablony gier 2D w Godot 4.8 (arcade, puzzle, karcianka) +
   LLM z Chat+ generujący parametry/sceny/GDScript w piaskownicy
   szablonu; weto człowieka przed eksportem.
5. Walidator grafu dialogów/zadań (BFS: osiągalność, martwe gałęzie)
   + automatyczny playtest botem; raport zamiast „dowodu formalnego".
6. Eksport: APK Android + Web (link do udostępnienia) + paczka
   `.oxg` v0 (dane gry + manifest provenance + SHA-256, bez kodu
   pobieranego z sieci). Pomiar na prawdziwym telefonie: czas
   generacji, RAM, FPS — dopiero potem liczby w dokumentacji.
7. Audio Tier 0: Kokoro TTS + ACE-Step stemy (po intake), głośność
   -14 LUFS, znakowanie C2PA manifestem paczki.

### Faza 2 — Tier 1 indie 3D
8. Małe sceny 3D Godot (renderer Mobile), import glTF, opcjonalnie
   DA3-Small (głębia ze zdjęcia → heightfield/kolizja) po konwersji
   mobilnej i pomiarach; TRELLIS.2 tylko backend/CI do assetów PBR.
9. Role studia 6–12 (level, narracja, QA, build) na orkiestracji
   z Fazy 0; Ai-game-factory po audycie FLOOT jako katalog MCP.
10. CI/CD GitHub Actions: build APK/Web, testy grafu, paczka `.oxg`
    w Releases; zgodność sklepowa eksportowanych gier (AI Act,
    Google Play, Steam) wg zweryfikowanych zasad.

### Faza 3 — dopiero po dowodach z Faz 1–2
11. Cutscenki (wybrane typy, nie 16), lip-sync, spatial audio,
    większe światy ze streamingiem komórek w Godot; ocena, czy
    własny runtime C++/Vulkan jest w ogóle potrzebny.
12. D2C Hub 92%: osobna decyzja biznesowo-prawna (podmiot, płatności,
    VAT, moderacja UGC) — nie element silnika; wcześniej dystrybucja
    przez istniejące sklepy i linki Web.
13. Android XR / WASI / formalna weryfikacja SMT: projekty badawcze
    z kryteriami stopu, nie obietnice roadmapy.

## 6. Podział: Chat+ vs Game Builder

- **W Chat+**: lokalny LLM i katalog modeli, MCP, pamięć, głos
  (TTS/STT), provenance, bezpieczeństwo i licencje — wspólny fundament.
- **Osobny moduł Game Builder** (repozytorium/moduł obok Chat-):
  szablony Godot, walidator grafów, eksport `.oxg`, potok assetów
  (DA3/TRELLIS/FLUX po intake), role studia. Łączy się z Chat+
  przez MCP/API lokalnego modelu, nie przez wmieszanie w aplikację czatu.
- **Poza zakresem do odwołania**: własny silnik AAA, hub D2C,
  175 ról, 16 cutscenek, WASI kartridż z kodem natywnym.
