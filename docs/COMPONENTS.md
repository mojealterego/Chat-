# Rejestr komponentów Chat+

Stan na 30.12.2026. Decyzja Andrzeja: w skład projektu Chat+ (repo
`mojealterego/Chat-`) wchodzą repozytoria i paczki wymienione poniżej oraz
treść PDF-ów, które Andrzej prześle — rozpisywana od razu w tym repozytorium
(procedura: `intake/README.md`). Komponenty niezgodne licencyjnie nie są
kopiowane — zastępuje je własna wersja zgodna z projektem, odnotowana
w kolumnie „Decyzja”. Oryginalne repozytoria źródłowe zostają bez zmian;
Chat- tylko czyta i kopiuje z nich.

Inwentaryzacja 30.12.2026: **wszystkie 41 repozytoriów jest dostępnych**
przez instalację GitHub — żadne repo nie zwróciło 404 (w tym `Digital-Life`
i `Knowledge-projects`, wcześniej niedostępne; `MyGirlGPT`, `MumbleLink`
i `multidim-image-augmentation` nie mają gałęzi `main` — podano HEAD gałęzi
domyślnej). `ai-game-builder` podano dwukrotnie — liczony raz.
Priorytet: 5 = najwyższy.

## Tabela komponentów

| # | Repozytorium | HEAD main | Język / rozmiar | Licencja | Co wnosi do Chat+ | Decyzja / integracja | Prio |
|---|---|---|---|---|---|---|---|
| 1 | paulaai2 | `472d1d5` 30.12 | JS/React + Kotlin, ~216 plików | brak; scaffold Base44, zależności npm | brakująca warstwa czatu: kontrakt routingu modeli P17, wzorzec zgody, moduły Android | własny adapter `ChatGateway` wg kontraktu; części Base44/ElevenLabs zastąpić własną implementacją | 5 |
| 2 | Omega-Atomic-Chat | `0137fb3` 29.12 | TS/TSX + Rust, ≥6322 pliki, ≥106 MiB | LICENSE jest, typ **niezweryfikowany**; third-party osobno | kompletny klient czatu z lokalnymi modelami — najbliższy warstwie czatu/inferencji | najpierw referencja projektowa + własny zamiennik Kotlin/Compose; kod dopiero po weryfikacji LICENSE | 5 |
| 3 | OMEGA-MCP-Server | `8340d6d` 26.12 | TypeScript, ~1,7 MB | brak (`private: true`) | warstwa narzędzi MCP dla czatu | `components/omega-mcp-server/` sidecar Node + klient MCP w Kotlinie | 5 |
| 4 | Knowledge-projects | `a4013c7` 29.12 | MD/Python/Rust, >1028 plików, 299 submodułów | brak w korzeniu; licencje upstream w środku | katalog modeli HF/GGUF, silniki inferencji, provenance/RAG | tylko selektywny wyciąg katalogu modeli; submoduły jako odnośniki | 4 |
| 5 | Projekt-ALETHEIA-AI- | `9f62616` 29.12 | Python, 72 pliki | brak | provenance/wiarygodność odpowiedzi: rekordy twierdzeń, ledger, Ed25519 | `components/aletheia/` + adapter rekordu dowodowego czatu | 4 |
| 6 | ocaf-runtime | `ae7d806` 23.12 | Rust, root 34 pozycje | brak pliku; `Cargo.toml` MIT; `vendor/` EPL-2.0 OR Apache-2.0 | walidator nagłówków GGUF, runtime agentowy | wybrane moduły (gguf_header) albo własna wersja; vendor z licencjami albo zależności crates.io | 4 |
| 7 | Omnitemporal-memory | `6b06e8a` 17.12 | Python, `src/` 78 plików | brak | pamięć czatu, mmap/matvec GGUF, cache KV | adapter + port wybranych modułów, nie hurtowo | 4 |
| 8 | Ai-game-factory | `8ea5bc7` 27.12 | TypeScript + Kotlin, 193 pliki | brak; `FLOOT-SOURCE-SNAPSHOT.md` do audytu | katalog MCP, traceability GF-001, zalążek Androida | selektywnie po audycie snapshotu FLOOT | 4 |
| 9 | Server | `89f45ac` 23.12 | Python, ~6 MB, atlas 63 moduły | brak; opcjonalny `universal-brain` Meta FAIR | backend/offload, inwentaryzacja modeli, llama.cpp na Termux | kopia wybranych części do `components/server/`; oryginał bez zmian; `universal-brain` nie włączać bez osobnej decyzji | 3 |
| 10 | Matematyka | `bcfc533` 29.12 | Python, 9 plików, ~53 KB | brak | walidacja katalogu MSC2020, audyt źródeł | `components/matematyka/` narzędzia Python | 3 |
| 11 | Art-Mat-Engine- | `333115c` 29.12 | Python + Lean, 46 plików | brak | algebra uniwersalna/logika, weryfikacja formalna | `components/art-mat-engine/` adapter Python; Lean jako dokumentacja | 3 |
| 12 | ai-game-builder | `0d47ad5` 27.12 | Python/C#, 63 submoduły silników | brak; submoduły = cudze licencje | kanoniczne provenance AetherForgeMCP | tylko moduł provenance/IR; submodułów silników nie włączać | 2 |
| 13 | Super-Brain- | `0130fd2` 28.12 | Python, 88 plików | brak; pochodzenie `packages/*.b64` i referencji nieustalone | narzędzia checkpointów/shardów wag | tylko dokumentacja/adapter; `.b64` i `references/` nie włączać bez audytu pochodzenia | 2 |
| 14 | Digital-Life | `37ab3f2` 27.12 | Python, ≥10318 plików, ≥348 MiB | brak w root; licencje podkomponentów | agregat integracji AI | wyłącznie selektywne wydobycie pojedynczych integracji po audycie licencji każdej | 2 |
| 15 | Sms-gateway | `a37d1e0` 29.12 | Python/FastAPI, 105 plików | brak; usługi zewnętrzne własne licencje | kanał SMS/głosowy | co najwyżej dokumentacja kontraktu API; backendu nie włączać | 2 |
| 16 | Problemy-milenijne | `fe71de9` 29.12 | Python + Lean, 901 plików | brak; `materiały źródłowe/` niezweryfikowane | taksonomia statusów twierdzeń | tylko dokumentacja; materiałów źródłowych nie kopiować | 1 |
| 17 | AI-New | `22e69e0` 29.12 | Lean, 94 pliki | brak; Mathlib Apache-2.0 upstream | formalizacja linear-attention | tylko dokumentacja/referencja | 1 |
| 18 | New-Math-Engine | `0c7ac00` 27.12 | Python/Lean/Coq, `src/` 505 plików | brak | korpus formalnej matematyki, adapter MCP | tylko dokumentacja/odnośnik; ewentualnie adapter MCP później | 1 |

| 19 | Omega-X-Evolution- | `cdb67fe` 11.12 | Python, ~11,8 MB | Apache-2.0 (baza ShinkaEvolve) | ewolucja workflow agentów, meta-genom/routing modeli, eksport SFT/DPO | selektywnie moduły Python z atrybucją/NOTICE; `third_party/` i `shinka/` sprawdzić osobno | 2 |
| 20 | OMEGA-Professional-Studio-PS | `f784232` 03.12 | Rust, ~7,2 MB, prywatne | dual MIT + Apache-2.0 (PhotoCraft) | studio foto Android-first; wzorce builda Android | dokumentacja/wzorce Gradle; kod cudzy tylko z atrybucją | 1 |
| 21 | LoLa-AI | `f4f8ac5` 02.12 | JavaScript, ~0,3 MB, prywatne | brak | lokalna inferencja GGUF, pobieranie z HF, sloty model/mmproj, karty postaci, lorebooki, trwałe rozmowy | selektywnie specyfikacja/architektura po audycie `vendor/` i `integrations/`; reszta własny zamiennik | 4 |
| 22 | OMEGA-Fusion | `6129479` 02.12 | Python, ~7,0 MB, prywatne | brak | builder Android/Docker, przypięte zależności llama.cpp, manifest SHA-256, raport APK | selektywnie skrypty buildera i pinowanie llama.cpp; licencje gitlinków sprawdzić przed kopiowaniem | 4 |
| 23 | Locally-XXX | `65c6079` 02.12 | TypeScript, ~13,2 MB | **AGPL-3.0-only** (nakładka na locally-uncensored) | inwentaryzator GGUF, UI lokalnych modeli, bramki testów | **własny zamiennik/dokumentacja** — kodu nie kopiować (copyleft), tylko koncepcje | 3 |
| 24 | Genesis | `2c18b56` 01.12 | Python, ~2,5 MB, prywatne | brak | narzędzia wiedzy: import/audit/formaty, indeksator specyfikacji | selektywnie narzędzia knowledge Python | 3 |
| 25 | Omega-Chat | `f2b899e` 01.12 | Kotlin, ~2,6 MB, prywatne | brak | natywna aplikacja Android czatu: polski UI, importer SHA-256, izolowane modele | selektywnie własny kod Kotlin; wykluczyć `imports/` i `upstream-apkm/` (cudzy korpus) | 5 |
| 26 | chat-ui | `cf44288` 01.12 | TypeScript/SvelteKit | Apache-2.0 (Hugging Face) | dojrzały UI czatu LLM, API OpenAI-compatible (llama.cpp server/Ollama) | referencja UX/protokołu lub backend/WebView z atrybucją HF; `.env` nie kopiować | 4 |
| 27 | High-Deep | `0acdf48` 30.11 | Python, pakiet ~115 KB | brak; 47 submodułów upstream, część reference-only | control-plane: routing backendów OpenAI-compatible, kolejka zadań, katalog modeli, memory, workflows | selektywnie własny kod (routing/kolejka/katalog); submodułów nie vendorować | 4 |
| 28 | GeoDepth | `89e0dc1` 30.11 | Python, pakiet >200 KB | brak; DA3 Apache-2.0 wg NOTICE | rekonstrukcja głębi/3D, kwantyzacja AQ/INT8 | opcjonalny moduł vision Python; DA3 tylko z atrybucją | 2 |
| 29 | n8n-nodes-useapi | `86cef73` 29.11 (fork) | TypeScript, root ~496 KB | brak pliku; `package.json` MIT (upstream) | węzły n8n do generowania wideo/obrazów/muzyki (usługa płatna) | nie kopiować do APK; ewentualnie własny cienki klient REST z kluczem użytkownika | 2 |
| 30 | n8n-nodes-futureagi | `b8bb094` 29.11 (fork) | TypeScript, root ~1,33 MB | MIT | wersjonowanie promptów, ewaluacja jakości/bezpieczeństwa, logowanie wykonań | wzorzec własnej lokalnej ewaluacji/logowania; MIT z atrybucją | 3 |
| 31 | MyGirlGPT | master `a5a3de0` 29.11 (fork, brak main) | Python + TypeScript | **brak** (upstream Synthintel0) | persona, bot Telegram, lokalny LLM, TTS, generowanie obrazów | **własny zamiennik** inspirowany architekturą; kodu nie kopiować; uwaga: `.env` w `TelegramBot/` (tylko nazwa) | 3 |
| 32 | MumbleLink | develop `1d47cd1` 29.11 (fork, brak main) | Java, root ~24 KB | **LGPL-3.0** | mod Minecraft: pozycyjny VOIP Mumble | **odrzucić** — copyleft i brak związku z czatem; ewentualnie własny positional audio na WebRTC | 1 |
| 33 | multidim-image-augmentation | master `ae6328c` 29.11 (fork, brak main) | C++ + Python | Apache-2.0 (google-deepmind) | augmentacja obrazów 2D/3D TensorFlow | nie do APK; co najwyżej offline pipeline vision jako zależność pip z NOTICE | 1 |
| 34 | mujoco_menagerie | `8598286` 29.11 (fork) | Python/XML, dziesiątki modeli robotów | agregat licencji per katalog (MIT/BSD/Apache i in.) | modele robotów MuJoCo | **odrzucić z Chat+**; ewentualnie pojedynczy model z własną licencją | 1 |
| 35 | mujoco | `0eaa683` 29.11 (fork) | C++, 37 wpisów w korzeniu | Apache-2.0 | symulator fizyki MuJoCo | nie osadzać w APK; co najwyżej zewnętrzne narzędzie Python z licencją/NOTICE | 1 |
| 36 | motion-forecasting | `c9e73eb` 29.11 (fork) | Python | **CC BY-NC 4.0** | prognozowanie ruchu zwierząt | **nie kopiować** — zakaz komercyjny; pominąć albo własny zamiennik od zera | 1 |
| 37 | mobile-use | `84d53ce` 29.11 (fork) | Python | Apache-2.0 + NOTICE | agent AI sterujący Androidem/iOS językiem naturalnym | opcjonalne narzędzie hosta (ADB), nie w APK; zgoda użytkownika i zabezpieczenia; Apache/NOTICE | 4 |
| 38 | mobile-mcp | `f097d50` 29.11 (fork) | TypeScript | Apache-2.0 | serwer MCP automatyzacji mobilnej (accessibility, tapy, emulator) | zewnętrzne narzędzie testowe i wzorzec protokołu MCP; nie osadzać Node w aplikacji | 4 |
| 39 | MMVC_Trainer | `2f6db66` 29.11 (fork) | Jupyter/Python | MIT | trener konwersji głosu, eksport ONNX | trening offline; do aplikacji tylko model; noty MIT, zgody na głosy osobno | 3 |
| 40 | mini-mobile-7 | `6affefc` 29.11 | Shell | brak | prywatna sieć LTE/5G (Open5GS, UERANSIM, Kamailio, srsRAN) | nie kopiować do czasu licencji; ewentualnie osobne lab testów sieci | 1 |
| 41 | MetaGPT | `cc5b39e` 29.11 (fork) | Python | MIT | framework multi-agentowy, orkiestracja ról/workflow | adaptować wzorce/wybrane moduły jako narzędzie Python; nota MIT; dostosować do GGUF | 4 |

## Zasady licencyjne

- Z pierwszych 18 repo żadne nie ma zweryfikowanej licencji własnej w korzeniu
  (Omega-Atomic-Chat ma plik LICENSE o niezweryfikowanym typie;
  ocaf-runtime deklaruje MIT w `Cargo.toml` bez pliku). Kod Andrzeja
  traktujemy jako własny, ale **projekt Chat+ potrzebuje własnego pliku
  LICENSE** — propozycja: MIT dla kodu własnego Andrzeja, z osobnymi
  licencjami zachowanymi przy komponentach third-party. Decyzja: Andrzej.
- Cudzy kod bez zgodnej licencji (submoduły silników w ai-game-builder,
  kopie upstream w Knowledge-projects, `vendor/` w ocaf-runtime,
  scaffold Base44 w paulaai2, materiały źródłowe w Problemy-milenijne,
  dane/wagi o nieustalonym pochodzeniu w Super-Brain- i Digital-Life)
  **nie jest kopiowany**. Zastępuje go własna implementacja zgodna
  z projektem, opisana w `components/<nazwa>/PROVENANCE.md`.
- Kolejne 23 repo (19–41): licencje zweryfikowane w plikach — Apache-2.0
  (Omega-X-Evolution-, chat-ui/Hugging Face, mujoco, mobile-use,
  mobile-mcp, multidim-image-augmentation), MIT (MetaGPT, MMVC_Trainer,
  n8n-nodes-futureagi), dual MIT+Apache (OMEGA-Professional-Studio-PS),
  agregat per katalog (mujoco_menagerie). **Niezgodne/wykluczone:**
  Locally-XXX AGPL-3.0 i MumbleLink LGPL-3.0 (copyleft — własny zamiennik
  albo odrzucenie), motion-forecasting CC BY-NC (zakaz komercyjny — nie
  kopiować), MyGirlGPT i mini-mobile-7 bez licencji (nie kopiować),
  n8n-nodes-useapi MIT tylko w `package.json` bez pliku (potwierdzić przed
  kopiowaniem). Brak licencji w repo własnych (LoLa-AI, OMEGA-Fusion,
  Genesis, Omega-Chat, High-Deep, GeoDepth) — kod Andrzeja jako własny,
  cudze składniki (`vendor/`, gitlinki, submoduły, DA3, `upstream-apkm/`)
  osobno wg ich licencji.
- Sekrety: odnotowano tylko nazwy plików `.env` (chat-ui,
  MyGirlGPT/TelegramBot) i `.env.example`; treści nie pobierano. Przy kopiowaniu wykluczać
  `.env*`, `*secret*`, klucze, keystore'y i katalogi typu `vps/secrets/`;
  w raportach tylko nazwy plików, nigdy wartości.

## Kolejność włączania (punkt po punkcie, zapisy na main)

1. Rejestr (ten plik) + procedura intake PDF/paczek. ← punkt 1
   Dopisanie kolejnych 23 repo (19–41) do rejestru. ← punkt 2
2. Warstwa czatu: własny `ChatGateway` wg kontraktu paulaai2 (P17, zgoda)
   + referencja Omega-Atomic-Chat i Omega-Chat (Kotlin, polski UI,
   importer SHA-256); weryfikacja LICENSE Omegi; chat-ui jako referencja
   UX/protokołu OpenAI-compatible; LoLa-AI (sloty model/mmproj, karty
   postaci) i OMEGA-Fusion (builder/pinowanie llama.cpp) selektywnie.
3. OMEGA-MCP-Server jako sidecar + klient MCP; mobile-mcp jako narzędzie
   testowe/wzorzec protokołu, mobile-use jako opcjonalne narzędzie hosta.
4. ALETHEIA: rekord dowodowy odpowiedzi czatu. High-Deep: routing
   backendów/kolejka zadań/katalog modeli. MetaGPT: wzorce orkiestracji
   agentów. n8n-nodes-futureagi: wzorzec ewaluacji/logowania.
5. Katalog modeli z Knowledge-projects jako dane rejestru modeli.
6. Omnitemporal-memory (pamięć) i ocaf-runtime (walidacja GGUF) — porty.
7. Server: kopia wybranych części (offload/inwentaryzacja modeli).
8. Ai-game-factory (katalog MCP/traceability) po audycie FLOOT.
9. Matematyka, Art-Mat-Engine-, Genesis, Omega-X-Evolution- jako
   komponenty narzędzi Python.
10. ai-game-builder: moduł provenance AetherForgeMCP.
11. Głos/wizja opcjonalnie: MMVC_Trainer (model ONNX), GeoDepth (vision),
    MyGirlGPT wyłącznie jako własny zamiennik persony/TTS.
12. Pozostałe (Sms-gateway, Super-Brain-, Digital-Life, Problemy-milenijne,
    AI-New, New-Math-Engine, Locally-XXX, n8n-nodes-useapi,
    OMEGA-Professional-Studio-PS): dokumentacja i selektywne wydobycie po
    audycie licencji/pochodzenia. Odrzucone z Chat+: MumbleLink,
    mujoco_menagerie, mujoco, motion-forecasting, multidim-image-augmentation,
    mini-mobile-7 (powody licencyjne/brak związku — w tabeli).

Każdy włączony komponent dostaje `components/<nazwa>/PROVENANCE.md`:
źródło (repo, HEAD, data), licencja, co skopiowano, co zastąpiono własną
wersją i dlaczego, testy.
