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
