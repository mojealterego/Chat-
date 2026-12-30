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

| 42 | Meta3D | master `d5494fd` 29.11 (fork) | ReScript/JS, root 27 poz. | MIT (Meta3D authors) | platforma Web3D low-code: edytor/silnik 3D w przeglądarce | referencja; ewentualny moduł 3D jako WebView z atrybucją, nie rdzeń czatu | 2 |
| 43 | mersenne-twister-predictor | master `a731316` 29.11 (fork) | Python, root 8 poz. | **brak pliku LICENSE** | predykcja MT19937 z 624 liczb (CTF, audyt RNG) | **własny zamiennik / nie kopiować** — brak licencji; co najwyżej narzędzie testowe od zera | 1 |
| 44 | mdas_mongodb | master `cbc0caf` 29.11 (fork) | Docker/MongoDB, root 5 poz. | **brak pliku LICENSE** | obraz MongoDB + dataset restauracji do zajęć MDAS | **odrzucić** — brak licencji i związku z czatem; baza lokalna własna (Room/SQLite) | 1 |
| 45 | MCQ-Generator-Using-Langchain-and-OpenAI | `8d0256a` 29.11 (fork) | Python/Jupyter, root 12 poz. | MIT (Gaurav-Jaiswal-1) | generator pytań MCQ z PDF przez LangChain/OpenAI | referencja/wzorzec narzędzia Python (quiz z dokumentu) z atrybucją; podmienić OpenAI na lokalny GGUF | 3 |
| 46 | mcpo | `d8778f6` 29.11 (fork) | Python, root 12 poz. | MIT (Open WebUI) | proxy MCP→OpenAPI/REST z auth i autodokumentacją narzędzi | **włączyć z atrybucją** jako sidecar/narzędzie hosta łączące serwery MCP z klientem czatu; nie do APK | 4 |
| 47 | mcp-server-phone | `66a2c98` 29.11 (fork) | TypeScript, root 29 poz. | MIT (VirtualSMS) | serwer MCP: numery telefonów, SMS-weryfikacja, proxy (usługa płatna) | referencja protokołu MCP; ewentualnie własny cienki klient z kluczem użytkownika, nie osadzać | 2 |
| 48 | MCP-Server-Eleven-Labs | `8931ed9` 29.11 (własne, prywatne) | TypeScript, root 23 poz. | MIT (fotografandrzejmikulski-bit) | własny serwer MCP ElevenLabs (TTS/głos) z audytami i testami | **włączyć z atrybucją** jako opcjonalny sidecar głosowy; uwaga: `.env` i `.env.example` w korzeniu (tylko nazwy, nie kopiować) | 4 |
| 49 | mcp-server | `a49b7c3` 29.11 (fork) | TypeScript, root 14 poz. | MIT (SMS SERVICES PTE. LTD.) | serwer MCP numerów/SMS (200+ krajów, usługa płatna) | referencja; duplikat funkcji mcp-server-phone, nie osadzać | 2 |
| 50 | material-design-icons | master `3ccf481` 29.11 (fork) | ikony (SVG/font/PNG), root 13 poz. | Apache-2.0 (Google) | Material Symbols — ikony UI Androida | **włączyć z atrybucją** wybrane ikony do UI Chat+ (NOTICE/licencja przy zasobach) | 4 |
| 51 | MaxVideoAi | `d209bf7` 29.11 (fork) | TypeScript, root 47 poz., pliki korzenia ~2 MB | **BSL 1.1** (Adrien Millot) + NOTICE | platforma generowania/porównywania wideo AI (Sora/Veo/Kling…) | **odrzucić kod** — BSL: tylko użytek niekomercyjny do Change Date 2028-10-10 (potem Apache-2.0); co najwyżej referencja UX porównywarki modeli | 1 |
| 52 | localmind | `6d90b72` 29.11 (fork) | Dart/Flutter, root 21 poz. | MIT (Abdul Momin Sakib) | mobilny czat z lokalnymi GGUF/LiteRT on-device + klient MCP + Ollama/LM Studio/OpenRouter | **włączyć z atrybucją selektywnie / referencja projektowa** — najbliższy wzorzec UX i MCP w aplikacji mobilnej; port koncepcji do Kotlin/Compose | 5 |
| 53 | llama.cpp | master `f7b4d5d` 29.11 (fork) | C/C++, root 58 poz. | MIT (ggml authors); `licenses/` osobno | silnik inferencji GGUF — rdzeń lokalnych modeli Chat+ | **włączyć z atrybucją** jako zależność natywna (JNI/CMake), przypięta wersja + NOTICE; `vendor/` wg własnych licencji | 5 |
| 54 | LocalAI | master `6323f28` 29.11 (fork) | Go, root 55 poz. | MIT (Ettore Di Giacinto) | lokalny silnik AI zgodny z OpenAI API (LLM/wizja/głos/obraz) | referencja/wzorzec API i galerii modeli; opcjonalny backend hosta, nie do APK; uwaga: `.env` w korzeniu (tylko nazwa) | 4 |
| 55 | llmedge | `d59a644` 29.11 (fork) | Kotlin/Android, root 28 poz. | Apache-2.0; submoduły llama/whisper/stable-diffusion.cpp osobno | biblioteka Android: GGUF on-device przez llama.cpp JNI, pobieranie z HF, KV-cache, STT/TTS, OCR | **włączyć z atrybucją** jako kandydat na warstwę inferencji Android (zweryfikować submoduły i `CREDITS.md`); uwaga: `local.properties` w korzeniu (tylko nazwa) | 5 |
| 56 | lean4 | master `0ec1c28` 29.11 (fork) | Lean/C++, root 27 poz. | Apache-2.0 (+ `LICENSES/`) | język i prover Lean 4 | referencja; narzędzie hosta do weryfikacji formalnej, nie do APK | 2 |
| 57 | langgraph | `4c416a0` 29.11 (fork) | Python, root 12 poz. | MIT (LangChain, Inc.) | grafy agentów: trwały stan, checkpointy, human-in-the-loop | **włączyć z atrybucją** jako narzędzie Python orkiestracji agentów / wzorzec maszyny stanów czatu | 4 |
| 58 | langchain | master `33e3336` 29.11 (fork) | Python, root 17 poz. | MIT (LangChain, Inc.) | framework integracji LLM, narzędzi i RAG | włączyć z atrybucją selektywnie jako zależność narzędzi Python (nie vendorować całości); endpoint lokalny GGUF zamiast chmury | 3 |
| 59 | langflow | `dd60bf8` 29.11 (fork) | Python+TS, root 46 poz., pliki korzenia ~3,7 MB | MIT (Langflow) | wizualny builder agentów/workflow AI | referencja UX buildera przepływów; ewentualnie narzędzie hosta; uwaga: `.env.example`, `.secrets.baseline` (tylko nazwy) | 3 |
| 60 | hhvm | master `3660b3c` 29.11 (fork) | C++, root 32 poz. | PHP License 3.01 + Zend Engine License 2.0 (brak zwykłego LICENSE) | maszyna wirtualna Hack/PHP | **odrzucić** — brak związku z czatem/GGUF; licencje niestandardowe; uwaga: pliki `*.kms-ciphertext` w korzeniu (tylko nazwy) | 1 |
| 61 | hermes-mobile | dev `e948777` 29.11 (fork, brak main jako domyślnej) | Kotlin/Compose, root 21 poz. | Apache-2.0 | natywny klient Android czatu z agentem (streaming, sesje, cron, Material You) | **włączyć z atrybucją selektywnie / referencja** — wzorzec UI i protokołu klienta czatu Android; uwaga: `.envrc` w korzeniu (tylko nazwa) | 5 |
| 62 | mcp-coding-agent | `d2da672` 29.11 (własne) | Python, root 13 poz. | **brak pliku LICENSE** (kod własny) | własny Agents Builder przez MCP: orkiestracja agentów kodujących, cykl plan→test→naprawa | **włączyć jako kod własny** (narzędzie Python/MCP do budowy Chat+); dodać LICENSE projektu; uwaga: `.env.example` (tylko nazwa) | 4 |
| 63 | mcp | `1405e76` 29.11 (fork) | JSON/katalog, root 5 poz. | Apache-2.0 (IBM) | katalog serwerów/klientów MCP IBM (`mcp.json`) | referencja/katalog do wyboru serwerów MCP z atrybucją; sam w sobie bez kodu | 3 |
| 64 | MaxKB | v2 `d265938` 29.11 (fork, gałąź domyślna v2) | Python+Vue, root 19 poz. | **GPL-3.0** | platforma agentów enterprise z bazą wiedzy/RAG | **własny zamiennik / nie kopiować kodu** — copyleft GPL-3.0 niezgodny z włączeniem do Chat+; tylko koncepcje RAG/bazy wiedzy od zera | 2 |
| 65 | maui | `66a7111` 29.11 (fork) | C#/.NET, root 40 poz. | MIT (.NET Foundation) + THIRD-PARTY-NOTICES | framework UI multiplatform (.NET MAUI) | referencja; Chat+ jest Kotlin/Compose — nie włączać | 1 |
| 66 | MATS-Grants | `9bae77e` 29.11 (własne) | Python, root 10 poz. | **brak pliku LICENSE** (kod własny) | dossier badawcze MATS + prototyp testów reprezentacji (scheming/oversight) | referencja badawcza; ewentualne narzędzia ewaluacji bezpieczeństwa modeli jako kod własny; dodać LICENSE | 2 |
| 67 | mathlib4 | master `1eca142` 29.11 (fork) | Lean, root 32 poz. | Apache-2.0 | biblioteka matematyki Lean 4 | referencja; korpus do weryfikacji formalnej na hoście, nie do APK | 2 |
| 68 | mathematics_in_lean | master `c6bf9de` 29.11 (fork) | Lean/HTML, root 17 poz., pliki korzenia ~1,25 MB | Apache-2.0 | podręcznik Mathematics in Lean (+ PDF) | referencja/dokumentacja; treści tylko z atrybucją Apache-2.0 | 1 |
| 69 | mathematics_dataset | master `76942cd` 29.11 (fork) | Python, root 6 poz. | Apache-2.0 (DeepMind) | generator zadań matematycznych Q&A | **włączyć z atrybucją** jako narzędzie Python generowania danych testowych/quizów dla czatu | 3 |
| 70 | mathematics_conjectures | `a38b950` 29.11 (fork) | Jupyter, root 6 poz. | Apache-2.0 (kod); dane/wagi CC BY 4.0 wg README | notebooki DeepMind: intuicja matematyczna + ML (teoria reprezentacji/węzłów) | referencja badawcza; dane tylko z atrybucją CC BY 4.0, nie do APK | 1 |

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

### Kolejne 29 repo (42–70)
- **Zgodne, włączenie z atrybucją:** MIT — Meta3D, MCQ-Generator,
  mcpo, mcp-server-phone, MCP-Server-Eleven-Labs (własne), mcp-server,
  localmind, llama.cpp, LocalAI, langgraph, langchain, langflow, maui;
  Apache-2.0 — material-design-icons, llmedge, lean4, hermes-mobile,
  mcp (IBM), mathlib4, mathematics_in_lean, mathematics_dataset,
  mathematics_conjectures (kod). Przy Apache-2.0 zachować NOTICE i oznaczać
  zmiany; submoduły/vendor (llama.cpp `vendor/`+`licenses/`, llmedge
  submoduły cpp, lean4 `LICENSES/`) wg ich własnych licencji.
- **Niezgodne / wykluczone z kopiowania:**
  - **MaxKB — GPL-3.0 (copyleft):** kodu nie włączać do Chat+; własny
    zamiennik koncepcji RAG/bazy wiedzy.
  - **MaxVideoAi — BSL 1.1:** wyłącznie użytek niekomercyjny/badawczy do
    Change Date 2028-10-10, potem Apache-2.0; do tego czasu kod odrzucony
    dla produktu.
  - **mersenne-twister-predictor i mdas_mongodb — brak licencji (forki
    cudze):** nie kopiować; własny zamiennik albo odrzucenie.
  - **hhvm — PHP 3.01 + Zend 2.0:** licencje niestandardowe i brak związku
    z projektem; odrzucić.
  - **mathematics_conjectures:** kod Apache-2.0, ale dane/wagi CC BY 4.0 —
    osobna atrybucja przy ewentualnym użyciu danych.
- **Kod własny bez pliku LICENSE:** mcp-coding-agent, MATS-Grants
  (MCP-Server-Eleven-Labs ma MIT). Traktować jako własny Andrzeja, ale przed
  włączeniem dodać LICENSE zgodny z decyzją dla całego Chat+.
- **Sekrety — tylko nazwy plików w korzeniu, treści nie pobierano:**
  `.env` (MCP-Server-Eleven-Labs, LocalAI), `.env.example`
  (MCP-Server-Eleven-Labs, langflow, mcp-coding-agent), `.envrc`
  (hermes-mobile), `.secrets.baseline` (langflow), `local.properties`
  (llmedge), `gpg-key.kms-ciphertext` i `main-repo-push-key.kms-ciphertext`
  (hhvm). Przy kopiowaniu wykluczać `.env*`, `local.properties`, klucze
  i ciphertexty.
- Usługi płatne za serwerami MCP (mcp-server-phone, mcp-server,
  ElevenLabs): licencja kodu MIT nie obejmuje usługi — klucz/konto
  użytkownika i osobne warunki dostawcy.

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


## Aktualizacja 30.12.2026 — paczki i repo 42–70

Rejestr ma **70 repozytoriów** (41 + 29). Paczki z intake (10 ZIP,
rozpisane w `intake/<paczka>/TRESC.md`, indeks `intake/INDEX.md`):
NewGPT (włączyć, prio 5 — szkielet Android+GGUF), AG2 (własny zamiennik
wzorca agentów, prio 4), awesome-private-ai (dokumentacja CC0, prio 3),
blood-dev i ARGON AV i autogen (własny zamiennik/referencja, prio 2),
Depth-Anything-3, DSH-Spicy, h3-lora-porn, qwen21-nsfw-pose-skill
(odrzucone, prio 1 — GPU/NSFW/brak związku z czatem GGUF).
Samych ZIP-ów ani wag modeli nie ma na main.

Kolejność włączania zaktualizowana o priorytety 42–70 i paczki:
warstwa czatu i inferencja najpierw (NewGPT, llama.cpp, llmedge,
localmind, hermes-mobile, Omega-Chat/Omega-Atomic-Chat, paulaai2),
potem MCP (OMEGA-MCP-Server, mcpo, MCP-Server-Eleven-Labs,
mcp-coding-agent, mobile-mcp), agenci (AG2 jako własny zamiennik,
langgraph, MetaGPT), katalog modeli i RAG własny (MaxKB GPL tylko
koncepcje), ikony material-design-icons, reszta referencja/dokumentacja.
Odrzucone: MaxVideoAi (BSL), hhvm, mdas_mongodb, maui i paczki prio 1.

## Aktualizacja 30.12.2026 — analiza wszystkich repozytoriów konta

Przeanalizowano wszystkie **774 repozytoria** konta mojealterego
(150 własnych + 624 forki). Pełna tabela 704 nowych repo:
`docs/ANALIZA_WSZYSTKICH_REPO.md`. Poniżej dopisano do rejestru tylko
pozycje z decyzją włączyć / własny zamiennik / referencja i priorytetem ≥3
(165 repo; numeracja ciągła od 71). Pozostałe nowe repo są
odrzucone albo prio ≤2 — zostają w tabeli analizy, bez wpisu w rejestrze.

| # | Repozytorium | Typ | Język / rozmiar | Licencja (API) | Co wnosi do Chat+ | Decyzja | Prio |
|---|---|---|---|---|---|---|---|
| 71 | agent | fork | TypeScript, 6025 KB | Apache-2.0 | MCP: Agregator wielu serwerów MCP w jeden, wzorzec kluczowy | referencja | 5 |
| 72 | anything-llm | fork | JavaScript, 84918 KB | MIT | czat: Local-first czat, RAG i agenci, wzorzec produktu | referencja | 5 |
| 73 | Box | fork | Kotlin, 73380 KB | NOASSERTION | czat: Offline AI suite na Androida, licencja niejasna | własny zamiennik | 5 |
| 74 | engram | fork | TypeScript, 3238 KB | NOASSERTION | pamięć: Trwała pamięć agentów MCP-native, licencja niejasna | własny zamiennik | 5 |
| 75 | gallery | fork | Kotlin, 14088 KB | Apache-2.0 | inferencja GGUF: On-device ML/GenAI Google, modele lokalne Android | referencja | 5 |
| 76 | graphiti | fork | Python, 14023 KB | Apache-2.0 | pamięć: Grafy wiedzy realtime dla agentów, pamięć temporalna | referencja | 5 |
| 77 | Kai | fork | Kotlin, 1614281 KB | Apache-2.0 | czat: Kotlin, agent OpenClaw w kieszeni, ogromny fork | referencja | 5 |
| 78 | llama_index | fork | Python, 429454 KB | MIT | pamięć: LlamaIndex: RAG i łączniki danych dla LLM | referencja | 5 |
| 79 | Llamatik | fork | Kotlin, 204309 KB | MIT | inferencja GGUF: Kotlin Multiplatform: llama.cpp, whisper.cpp, STT, obrazy | włączyć | 5 |
| 80 | local-llms-on-android | fork | Kotlin, 129293 KB | MIT | inferencja GGUF: Lokalne LLM Android LiteRT/ONNX, czat offline | włączyć | 5 |
| 81 | maid | fork | TypeScript, 78348 KB | MIT | inferencja GGUF: Klient llama.cpp lokalnie; wzór UX i integracji modeli | referencja | 5 |
| 82 | maskan | fork | Kotlin, 5922 KB | GPL-3.0 | czat: Android czat multi-provider BYOK; GPL, pisać własny | własny zamiennik | 5 |
| 83 | mcp-context-forge | fork | —, 458846 KB | Apache-2.0 | MCP: Gateway i rejestr MCP; wzór proxy dla Chat+ | referencja | 5 |
| 84 | NewGPT | własne | Kotlin, 6694 KB | brak/nieustalona | inferencja GGUF: Kotlin Compose, lokalne GGUF, pamięć, agenci, MCP | włączyć | 5 |
| 85 | OGAM | fork | TypeScript, 202516 KB | MIT | inferencja GGUF: Offline GGUF, wizja i głos na telefonie; kluczowy wzór | referencja | 5 |
| 86 | ollama | fork | Go, 64660 KB | MIT | inferencja GGUF: Silnik lokalnych LLM; wzór API i zarządzania modelami | referencja | 5 |
| 87 | oxproxion | fork | —, 16689 KB | Apache-2.0 | czat: Android klient LLM; bezpośredni wzór dla Chat+ | referencja | 5 |
| 88 | PhoneClaw | fork | —, 132525 KB | Apache-2.0 | agenci: Runtime agentów on-device na telefonie; bardzo trafne | referencja | 5 |
| 89 | pocketpal-ai | fork | —, 51476 KB | MIT | inferencja GGUF: LLM bezpośrednio na telefonie; kluczowy wzór mobilny | referencja | 5 |
| 90 | Rivo-Agent-Application | fork | —, 11059 KB | MIT | inferencja GGUF: Mobilny asystent GGUF local-first; bezpośredni wzór | referencja | 5 |
| 91 | saient | fork | —, 34212 KB | brak/nieustalona | inferencja GGUF: Mobilne AI on-device czat i obraz; brak licencji | własny zamiennik | 5 |
| 92 | Uncensored-Local-AI-Multiplatform | fork | —, 413 KB | brak/nieustalona | inferencja GGUF: Flutter GGUF offline Android; brak licencji | własny zamiennik | 5 |
| 93 | activepieces | fork | TypeScript, 499476 KB | NOASSERTION | MCP: Automatyzacje i ~400 MCP, licencja niejasna | własny zamiennik | 4 |
| 94 | Ageni-AI-mojealterego | własne | Python, 510 KB | brak/nieustalona | agenci: 191 agentów, wspólny runtime i policy gateway | włączyć | 4 |
| 95 | Agent-Android | własne | TypeScript, 41 KB | brak/nieustalona | MCP: Serwer MCP, skills, plugin, bramki zatwierdzania | włączyć | 4 |
| 96 | agent-framework | fork | Python, 114565 KB | MIT | agenci: Framework orkiestracji agentów Microsoftu, wzorce Python/.NET | referencja | 4 |
| 97 | Agent-God-Level-Omega | własne | JavaScript, 2043 KB | brak/nieustalona | agenci: Wbudowane MCP, głos, bramki bezpieczeństwa agentów | włączyć | 4 |
| 98 | agenticSeek | fork | Python, 26205 KB | GPL-3.0 | agenci: Lokalny autonomiczny agent bez API, GPL | własny zamiennik | 4 |
| 99 | agents-voice | fork | Python, 23836 KB | Apache-2.0 | głos: Framework agentów głosowych realtime, LiveKit | referencja | 4 |
| 100 | agentskills | fork | Python, 744 KB | Apache-2.0 | agenci: Specyfikacja Agent Skills, format do przyjęcia | referencja | 4 |
| 101 | Android-Agent- | własne | Python, 121 KB | brak/nieustalona | agenci: Agent Android Python, wymaga audytu modułów | włączyć | 4 |
| 102 | Android-AI-Studio | własne | Python, 393 KB | brak/nieustalona | wizja: Compose, FastAPI i ComfyUI, generacja obrazu wideo | włączyć | 4 |
| 103 | AURELIS-AI | własne | TypeScript, 708 KB | NOASSERTION | czat: Streaming czatu, historia, dokumenty, premium UI | włączyć | 4 |
| 104 | autogen | fork | Python, 121156 KB | CC-BY-4.0 | agenci: Framework agentowy Microsoftu, wzorce rozmów agentów | referencja | 4 |
| 105 | awesome-mcp-servers | fork | —, 411872 KB | MIT | dokumentacja: Katalog serwerów MCP, źródło integracji | referencja | 4 |
| 106 | bisheng | fork | Python, 151380 KB | Apache-2.0 | pamięć: Platforma LLM: RAG, agenci, workflow, wzorce | referencja | 4 |
| 107 | breeze-tts | fork | Python, 139 KB | Apache-2.0 | głos: Inferencja TTS Breeze 2 w PyTorch | referencja | 4 |
| 108 | claude-code-android | fork | Shell, 2798 KB | MIT | agenci: Claude Code na Androidzie przez Termux/AVF | referencja | 4 |
| 109 | codex | fork | Rust, 314757 KB | Apache-2.0 | agenci: Agent kodujący terminalowy OpenAI, wzorce harnessu | referencja | 4 |
| 110 | Codex-Android | własne | Kotlin, 251 KB | brak/nieustalona | narzędzia: Kotlin Compose, GitHub i workspace agenta kodującego | włączyć | 4 |
| 111 | crewAI | fork | Python, 255776 KB | MIT | agenci: Orkiestracja agentów rolowych, wzorce zadań | referencja | 4 |
| 112 | DesktopCommanderMCP | fork | TypeScript, 67827 KB | MIT | MCP: MCP terminala i plików, wzorzec narzędzi lokalnych | referencja | 4 |
| 113 | dify | fork | TypeScript, 296407 KB | NOASSERTION | agenci: Workflow agentowe i RAG, licencja niejasna | własny zamiennik | 4 |
| 114 | Ed-AI | własne prywatne | Python, 43668 KB | brak/nieustalona | agenci: Bardzo duży własny kod AI, audyt modułów | referencja | 4 |
| 115 | elevenlabs-android | fork | Kotlin, 559 KB | MIT | głos: Oficjalny Kotlin SDK ElevenLabs, TTS/STT chmurowe | włączyć | 4 |
| 116 | elevenlabs-mcp | fork | Python, 579 KB | MIT | MCP: Oficjalny MCP ElevenLabs TTS/STT | referencja | 4 |
| 117 | enklayve | fork | Rust, 1337 KB | MIT | inferencja GGUF: Lokalny asystent llama.cpp/Qwen, dokumentowa inteligencja | referencja | 4 |
| 118 | episodic-memory | fork | TypeScript, 1293 KB | MIT | pamięć: Pamięć epizodyczna agentów, model do portu | referencja | 4 |
| 119 | ext-skills | fork | MDX, 169 KB | Apache-2.0 | MCP: Skille przez prymitywy MCP, specyfikacja | referencja | 4 |
| 120 | FastGPT | fork | TypeScript, 460216 KB | NOASSERTION | pamięć: Platforma wiedzy RAG na LLM, licencja niejasna | własny zamiennik | 4 |
| 121 | firecrawl-mcp-server | fork | JavaScript, 4322 KB | MIT | MCP: MCP scrapingu i wyszukiwania sieciowego | referencja | 4 |
| 122 | github-mcp-server | fork | Go, 35972 KB | MIT | MCP: Oficjalny serwer MCP GitHuba, integracja narzędziowa | referencja | 4 |
| 123 | gpt_mobile | fork | Kotlin, 8999 KB | GPL-3.0 | czat: Android czat multi-LLM BYOK, GPL | własny zamiennik | 4 |
| 124 | graphify | fork | Python, 12399 KB | Apache-2.0 | pamięć: Kod i dokumenty w graf wiedzy, RAG | referencja | 4 |
| 125 | honcho | fork | Python, 22184 KB | AGPL-3.0 | pamięć: Biblioteka pamięci agentów stanowych, AGPL | własny zamiennik | 4 |
| 126 | layla-sdk | fork | TypeScript, 151291 KB | Apache-2.0 | czat: SDK mini-aplikacji Layla, lokalny czat Android | referencja | 4 |
| 127 | Librechat-Mobile | fork | Kotlin, 64385 KB | MIT | czat: Kotlin/Compose klient LibreChat, komponenty UI czatu | włączyć | 4 |
| 128 | Local-Diffusion | fork | Dart, 59670 KB | Apache-2.0 | wizja: Stable Diffusion/FLUX lokalnie na telefonie | referencja | 4 |
| 129 | local-dream | fork | Kotlin, 14607 KB | NOASSERTION | wizja: SD na Androidzie Snapdragon NPU, licencja niejasna | własny zamiennik | 4 |
| 130 | locally-uncensored | fork | TypeScript, 32146 KB | AGPL-3.0 | czat: Lokalne studio czatu i agentów; AGPL wyklucza włączenie | własny zamiennik | 4 |
| 131 | lucidrag | fork | C#, 168150 KB | Unlicense | pamięć: Pełny RAG z GraphRAG; wzór architektury pamięci | referencja | 4 |
| 132 | mcp-toolbox | fork | —, 1439400 KB | Apache-2.0 | MCP: Serwer MCP do baz danych; wzór narzędzi danych | referencja | 4 |
| 133 | milvus | fork | —, 255671 KB | Apache-2.0 | pamięć: Baza wektorowa pod RAG; za ciężka do APK | referencja | 4 |
| 134 | Omega-Studio | własne | Python, 6300 KB | Apache-2.0 | narzędzia: Backend Python, pamięć, plan llama.cpp, Apache | włączyć | 4 |
| 135 | omega7-messenger | własne | Kotlin, 307 KB | brak/nieustalona | czat: Kotlin, Keystore, AES, biometria, parowanie QR | włączyć | 4 |
| 136 | OmniVoice | fork | —, 1187 KB | Apache-2.0 | głos: Klonowanie głosu TTS 600+ języków; model zewnętrzny | referencja | 4 |
| 137 | open-router-android-client | fork | —, 4006 KB | MIT | czat: Klient Android OpenRouter; kod do adaptacji z atrybucją | włączyć | 4 |
| 138 | OpenVoice | fork | —, 3944 KB | MIT | głos: Natychmiastowe klonowanie głosu; model zewnętrzny | referencja | 4 |
| 139 | phidata | fork | —, 59290 KB | Apache-2.0 | agenci: Asystenci z pamięcią, wiedzą i narzędziami; wzór frameworka | referencja | 4 |
| 140 | ragflow | fork | —, 165191 KB | Apache-2.0 | pamięć: Silnik RAG z agentami; wzór pipeline dokumentów | referencja | 4 |
| 141 | reor | fork | —, 98281 KB | AGPL-3.0 | pamięć: Lokalna baza wiedzy AI; AGPL, własna implementacja | własny zamiennik | 4 |
| 142 | rust-sdk | fork | Rust, 3284 KB | NOASSERTION | MCP: Oficjalny SDK MCP; licencja nieustalona w API | własny zamiennik | 4 |
| 143 | sannabotapp | fork | —, 38543 KB | brak/nieustalona | głos: Głosowy asystent Android sterujący telefonem; brak licencji | własny zamiennik | 4 |
| 144 | SillyTavern | fork | —, 215405 KB | AGPL-3.0 | czat: Frontend LLM dla power userów; AGPL wyklucza włączenie | własny zamiennik | 4 |
| 145 | stable-diffusion.cpp | fork | —, 163709 KB | MIT | wizja: Inferencja dyfuzji C/C++; osadzalna biblioteka natywna | włączyć | 4 |
| 146 | sugar | fork | —, 2238 KB | NOASSERTION | pamięć: Trwała pamięć agentów local-first; licencja nieustalona | własny zamiennik | 4 |
| 147 | THOR-AI | fork | —, 114263 KB | MIT | czat: Android BYOK LLM z agentami; trafny wzór | referencja | 4 |
| 148 | ToolNeuron | fork | —, 1019414 KB | MIT | inferencja GGUF: On-device AI Android, prywatność; trafny wzór | referencja | 4 |
| 149 | Uncensored-Local-Studio | fork | —, 4088 KB | MIT | inferencja GGUF: Studio GGUF i TTS desktop; wzór funkcji lokalnych | referencja | 4 |
| 150 | unsloth | fork | Python, 200631 KB | Apache-2.0 | inferencja GGUF: Trening i uruchamianie LLM, wsparcie GGUF; desktop | referencja | 4 |
| 151 | VoxCPM | fork | —, 4120 KB | Apache-2.0 | głos: Wielojęzyczny TTS i klonowanie; model zewnętrzny | referencja | 4 |
| 152 | ZeroAI | fork | —, 22870 KB | NOASSERTION | agenci: Agent Android Kotlin+Rust UniFFI; licencja nieustalona | własny zamiennik | 4 |
| 153 | zeroclaw | fork | —, 239803 KB | Apache-2.0 | agenci: Lekka infrastruktura osobistego asystenta AI | referencja | 4 |
| 154 | 500-AI-Agents-Projects | fork | Python, 1732 KB | MIT | agenci: Katalog przypadków użycia agentów, inspiracja funkcji | referencja | 3 |
| 155 | Aether-Photo-Video- | własne | Python, 497 KB | brak/nieustalona | wizja: Przetwarzanie foto i wideo w Pythonie | włączyć | 3 |
| 156 | AgentGPT | fork | TypeScript, 84684 KB | GPL-3.0 | agenci: Autonomiczni agenci w przeglądarce, GPL | własny zamiennik | 3 |
| 157 | agents | fork | Python, 4838 KB | MIT | agenci: Marketplace pluginów agentowych, wzorce skilli | referencja | 3 |
| 158 | Agents-for-Humans-Hackathon | własne | Python, 191 KB | MIT | agenci: Agenci Python MIT z hackathonu | włączyć | 3 |
| 159 | aider | fork | Python, 140383 KB | Apache-2.0 | agenci: Agent kodujący w terminalu, wzorce edycji plików | referencja | 3 |
| 160 | aihub | fork | Kotlin, 15636 KB | GPL-3.0 | czat: Kotlin, agregator asystentów WebView, GPL | własny zamiennik | 3 |
| 161 | alexandria-audiobook | fork | Python, 124840 KB | MIT | głos: Audiobooki multi-voice, klonowanie głosu, TTS | referencja | 3 |
| 162 | amplio | fork | Go, 1768 KB | Apache-2.0 | agenci: Lekki harness agentów długodystansowych w Go | referencja | 3 |
| 163 | anx-reader | fork | Dart, 143256 KB | MIT | narzędzia: Czytnik e-booków z AI, import dokumentów RAG | referencja | 3 |
| 164 | artemis | fork | Python, 26601 KB | Apache-2.0 | agenci: Automatyzacja Androida językiem naturalnym, wzorce narzędzi | referencja | 3 |
| 165 | AutoAgent | fork | Python, 172749 KB | MIT | agenci: Zero-code framework agentów LLM | referencja | 3 |
| 166 | AutoGPT | fork | Python, 305689 KB | NOASSERTION | agenci: Klasyczny autonomiczny agent, licencja niejasna | własny zamiennik | 3 |
| 167 | awesome-agent-skills | fork | —, 713 KB | MIT | dokumentacja: Katalog skilli agentowych do przeglądu | referencja | 3 |
| 168 | awesome-free-llm-apis | fork | JavaScript, 328 KB | CC0-1.0 | dokumentacja: Lista darmowych API LLM, opcja chmurowa | referencja | 3 |
| 169 | awesome-opensource-ai | fork | —, 10 KB | CC0-1.0 | dokumentacja: Katalog LLM, pamięci, RAG, inferencji lokalnej | referencja | 3 |
| 170 | bark | fork | Jupyter Notebook, 2610 KB | MIT | głos: Generatywny model audio/TTS Suno, ciężki | referencja | 3 |
| 171 | book-to-skill | fork | Python, 1666 KB | MIT | narzędzia: PDF książki na skill agenta, przydatny import | referencja | 3 |
| 172 | CALL-E-Your-Code-Is-Calling-Hacktown | własne | TypeScript, 445 KB | brak/nieustalona | głos: Połączenia głosowe TypeScript z hackathonu | referencja | 3 |
| 173 | ChatDev | fork | Python, 145423 KB | Apache-2.0 | agenci: Multi-agentowa współpraca deweloperska, wzorce ról | referencja | 3 |
| 174 | chathub | fork | TypeScript, 4947 KB | GPL-3.0 | czat: Klient czatu LLM, GPL, tylko wzorce UI | własny zamiennik | 3 |
| 175 | chrome-devtools-mcp | fork | TypeScript, 8861 KB | Apache-2.0 | MCP: MCP DevTools Chrome dla agentów kodujących | referencja | 3 |
| 176 | Cisza | własne | Kotlin, 1191 KB | AGPL-3.0 | czat: AGPL i SimpleX: tylko wzorce prywatności, własna implementacja | własny zamiennik | 3 |
| 177 | compose-multiplatform | fork | Kotlin, 192727 KB | Apache-2.0 | narzędzia: Compose Multiplatform Apache, baza UI aplikacji | włączyć | 3 |
| 178 | computer-use-linux | fork | Rust, 684 KB | MIT | MCP: Sterowanie pulpitem Linux przez MCP | referencja | 3 |
| 179 | deep-research-agent | fork | TypeScript, 166 KB | brak/nieustalona | agenci: Multi-agentowy deep research, brak licencji | własny zamiennik | 3 |
| 180 | Duix-Mobile | fork | C++, 397789 KB | NOASSERTION | wizja: Awatar realtime mobilny, licencja niejasna, ciężki | własny zamiennik | 3 |
| 181 | element-x-android | fork | Kotlin, 119196 KB | AGPL-3.0 | czat: Matrix messenger Kotlin/Compose, AGPL, wzorce czatu | własny zamiennik | 3 |
| 182 | elevenlabs-python | fork | Python, 7676 KB | MIT | głos: Python SDK ElevenLabs, narzędzia głosowe | referencja | 3 |
| 183 | example-remote-server | fork | TypeScript, 1023 KB | MIT | MCP: Przykładowy serwer MCP do testów klienta | referencja | 3 |
| 184 | firecrawl | fork | TypeScript, 90351 KB | AGPL-3.0 | narzędzia: Scraping sieci dla kontekstu LLM, AGPL | własny zamiennik | 3 |
| 185 | Flowise | fork | TypeScript, 62169 KB | NOASSERTION | agenci: Wizualne budowanie agentów, licencja niejasna | własny zamiennik | 3 |
| 186 | future-agi | fork | Python, 124188 KB | Apache-2.0 | agenci: Ewaluacja i obserwowalność agentów LLM | referencja | 3 |
| 187 | gemini-notebook-mcp-cli | fork | Python, 4558 KB | MIT | MCP: MCP i CLI do Gemini Notebook | referencja | 3 |
| 188 | git-mcp | fork | TypeScript, 30423 KB | Apache-2.0 | MCP: Zdalny MCP dokumentacji repozytoriów GitHub | referencja | 3 |
| 189 | Gra-dla-par | własne | Kotlin, 654 KB | brak/nieustalona | gry: Compose UI premium i bot LLM do ponownego użycia | referencja | 3 |
| 190 | ImandraX-DGM- | własne prywatne | Python, 1024 KB | brak/nieustalona | agenci: Prywatny system agentowy DGM do audytu | referencja | 3 |
| 191 | InvokeAI | fork | Python, 314817 KB | Apache-2.0 | wizja: Silnik Stable Diffusion, desktopowy, wzorce generacji | referencja | 3 |
| 192 | ivr-llm | fork | Python, 34602 KB | brak/nieustalona | głos: IVR z LLM po nazwie, brak licencji i opisu | własny zamiennik | 3 |
| 193 | JARVIS-2.0 | fork | JavaScript, 115 KB | brak/nieustalona | czat: Asystent AI na Androida, brak licencji | własny zamiennik | 3 |
| 194 | JARVIS-Omega-Infinity | własne | Python, 356 KB | brak/nieustalona | agenci: Katalog i orkiestracja agentów, głównie blueprint | referencja | 3 |
| 195 | jetpack-camera-app | fork | Kotlin, 5179 KB | Apache-2.0 | wizja: CameraX/Compose referencja aparatu Google | referencja | 3 |
| 196 | kernel-browser-automation-starter | własne | TypeScript, 169 KB | MIT | narzędzia: Automatyzacja przeglądarki jako narzędzie agenta, MIT | referencja | 3 |
| 197 | llm-graph-builder | fork | Jupyter Notebook, 54397 KB | Apache-2.0 | pamięć: Budowa grafów Neo4j z tekstu przez LLM | referencja | 3 |
| 198 | MahaTTS | fork | Python, 100 KB | Apache-2.0 | głos: Model TTS Apache; ocenić jakość i rozmiar | referencja | 3 |
| 199 | mobile-ai-agents | fork | —, 674 KB | MIT | agenci: Skille i workflow agentów mobilnych; materiał pomocniczy | referencja | 3 |
| 200 | n8n | fork | TypeScript, 426342 KB | NOASSERTION | narzędzia: Automatyzacja workflow z AI; fair-code, nie włączać | własny zamiennik | 3 |
| 201 | Nebius-x-NVIDIA-Global-AI-Hackathon | własne | Python, 75 KB | Apache-2.0 | inferencja GGUF: Inferencja GPU NVIDIA, Apache, wzorce wydajności | referencja | 3 |
| 202 | nightmare-mobile | fork | —, 162429 KB | NOASSERTION | wizja: Dyfuzja obrazu on-device Android; licencja nieustalona | własny zamiennik | 3 |
| 203 | notebooklm-mcp | fork | —, 60 KB | MIT | MCP: Serwer MCP NotebookLM; wzór researchu z cytatami | referencja | 3 |
| 204 | ODYN-Diffusion-Android | własne | Dart, 108 KB | brak/nieustalona | wizja: Dyfuzja obrazu Android w Dart | referencja | 3 |
| 205 | Omega-Hypercore | własne prywatne | Python, 590 KB | brak/nieustalona | narzędzia: Rdzeń Omega prywatny, możliwa infrastruktura agentów | referencja | 3 |
| 206 | OMEGA-X | własne | Python, 246 KB | MIT | agenci: System Omega MIT, wzorce agentowe | referencja | 3 |
| 207 | OMEGA-X-ANDROID-SECURITY-ABSOLUTE-FRONTIER-2026-2027- | własne prywatne | Python, 805 KB | brak/nieustalona | narzędzia: Wzorce bezpieczeństwa Android do selektywnego przejęcia | referencja | 3 |
| 208 | omega-x-neuromesh | własne | C++, 193 KB | MIT | narzędzia: Governance i bezpieczeństwo C++, MIT | referencja | 3 |
| 209 | OmniMAS-Advanced | własne | Kotlin, 41 KB | brak/nieustalona | agenci: Multi-agent Kotlin, mały rdzeń do przejęcia | włączyć | 3 |
| 210 | openai-cookbook | fork | —, 962737 KB | MIT | dokumentacja: Przykłady API OpenAI; materiał dokumentacyjny | referencja | 3 |
| 211 | opencode | fork | —, 309508 KB | MIT | agenci: Agent kodujący open source; wzór pętli agenta | referencja | 3 |
| 212 | OpenCodeEnterprise | własne | JavaScript, 276 KB | brak/nieustalona | narzędzia: Agent kodujący JavaScript, wzorce narzędzi | referencja | 3 |
| 213 | OpenHands | fork | TypeScript, 305150 KB | MIT | agenci: Rozwój wspierany AI; wzór agentów kodujących | referencja | 3 |
| 214 | openinterpreter | fork | —, 273238 KB | Apache-2.0 | agenci: Agent kodujący dla otwartych modeli; wzór narzędzi | referencja | 3 |
| 215 | OpenLLM | fork | —, 42806 KB | Apache-2.0 | inferencja GGUF: LLM jako API OpenAI-compatible; strona serwerowa | referencja | 3 |
| 216 | packages | fork | —, 10688 KB | MIT | głos: SDK ElevenLabs Agents TypeScript; integracja głosowa chmurowa | referencja | 3 |
| 217 | Procesor-neuronowy | własne prywatne | C++, 326 KB | brak/nieustalona | inne: Natywny rdzeń C++ i kontrakty wejścia multimodalnego | referencja | 3 |
| 218 | promptfoo | fork | —, 731609 KB | MIT | narzędzia: Testy promptów, agentów i RAG; narzędzie deweloperskie | referencja | 3 |
| 219 | RayCodes_Breeze_TTS_2 | fork | —, 3 KB | brak/nieustalona | głos: Lokalny TTS z klonowaniem; brak licencji | własny zamiennik | 3 |
| 220 | ride-voice-agent | fork | Python, 157 KB | brak/nieustalona | głos: Agent głosowy z narzędziami lokalnymi; brak licencji | własny zamiennik | 3 |
| 221 | sim | fork | —, 659722 KB | Apache-2.0 | agenci: Workspace budowy agentów i workflow; wzór UI | referencja | 3 |
| 222 | simplex-chat | fork | —, 453028 KB | AGPL-3.0 | czat: Wkład: czat; licencja restrykcyjna/brak, pisać własny odpowiednik | własny zamiennik | 3 |
| 223 | Stable-Diffusion-KMP | fork | —, 81910 KB | AGPL-3.0 | wizja: Klient Stable Diffusion Android/iOS; AGPL | własny zamiennik | 3 |
| 224 | substrate | fork | —, 37516 KB | Apache-2.0 | agenci: Rdzeń systemu agentów; ocenić architekturę | referencja | 3 |
| 225 | sugar-mcp | fork | —, 251 KB | MIT | MCP: Serwer MCP pamięci; zweryfikować zakres przed użyciem | referencja | 3 |
| 226 | SuperAGI | fork | —, 63451 KB | MIT | agenci: Framework autonomicznych agentów; wzór orkiestracji | referencja | 3 |
| 227 | TaskingAI | fork | —, 17147 KB | Apache-2.0 | agenci: Platforma aplikacji AI-native; wzór architektury | referencja | 3 |
| 228 | termux-app | fork | Java, 4870 KB | NOASSERTION | narzędzia: Terminal Android; wzór środowiska Python, licencja nieustalona | własny zamiennik | 3 |
| 229 | tortoise-tts | fork | —, 55498 KB | Apache-2.0 | głos: TTS wielogłosowy; ciężki model, tylko referencja | referencja | 3 |
| 230 | transformers | fork | —, 425799 KB | Apache-2.0 | inferencja GGUF: Biblioteka modeli ML; za ciężka do APK | referencja | 3 |
| 231 | tuskbot | fork | Go, 12766 KB | MIT | agenci: Osobisty asystent AI; wzór architektury bota | referencja | 3 |
| 232 | Unthinkable-AI- | własne | Python, 577 KB | brak/nieustalona | agenci: System AI Python do audytu agentów | referencja | 3 |
| 233 | USB-Uncensored-LLM | fork | —, 158 KB | brak/nieustalona | inferencja GGUF: Przenośne lokalne LLM; brak licencji, tylko koncepcja | własny zamiennik | 3 |
| 234 | voice-builder | fork | —, 502 KB | Apache-2.0 | głos: Narzędzie budowy głosów TTS; ocenić przydatność | referencja | 3 |
| 235 | VoxCPM2_portable | fork | —, 551 KB | brak/nieustalona | głos: Wkład: głos; licencja restrykcyjna/brak, pisać własny odpowiednik | własny zamiennik | 3 |

Kolejność włączania po analizie całości: najpierw rdzeń czatu i inferencji
(NewGPT, Llamatik, local-llms-on-android, llama.cpp, llmedge, localmind,
hermes-mobile, Omega-Chat/Atomic, paulaai2, pocketpal-ai/OGAM jako
referencje), potem MCP (OMEGA-MCP-Server, mcp-context-forge, agent,
Agent-Android, mcpo, mobile-mcp), agenci i pamięć (AG2 zamiennik,
langgraph, MetaGPT, graphiti, llama_index, anything-llm jako wzorce),
głos (elevenlabs-android, OmniVoice/OpenVoice/VoxCPM referencje),
katalog modeli i własny RAG, ikony, reszta referencja/dokumentacja.
Copyleft/bez licencji (SillyTavern, locally-uncensored, maskan, saient,
Box, engram, MaxKB) wyłącznie jako własne zamienniki.
