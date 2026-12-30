# Analiza wszystkich repozytoriów mojealterego pod integrację z Chat+

Stan na 30.12.2026. Pełna lista konta pobrana przez konektor GitHub
(search `user:mojealterego fork:true`, paginacja do końca):

- **774 repozytoria łącznie**: 150 własnych (125 publicznych + 25 prywatnych) i 624 forki upstream; publicznych na profilu 749.
- **70 repo** było już przeanalizowanych w rejestrze `docs/COMPONENTS.md` (pozycje 1–70) — oznaczone poniżej, bez dublowania.
- **704 repo przeanalizowano w tej rundzie** (120 własnych, w tym repo docelowe `Chat-`, oraz 584 forki) po nazwie, opisie, języku, rozmiarze, aktywności i licencji z API; dla najbardziej obiecujących własnych repo sprawdzono README.

## Rozkład decyzji (704 nowe)

- odrzucić: 409
- referencja: 200
- własny zamiennik: 74
- włączyć: 20
- docelowe: 1

Priorytety: 5 → 23, 4 → 61, 3 → 82, 2 → 127, 1 → 411.

Kategorie: brak związku 195, agenci 79, narzędzia 78, gry 51, wizja 48, głos 44, dokumentacja 37, czat 36, MCP 33, nauka 28, inferencja GGUF 21, inne 21, pamięć 19, granty 14.

Zasady: fork = cudzy kod upstream; MIT/Apache/BSD można włączyć z atrybucją
(zwykle jako zależność/referencję, bez vendorowania całości do APK);
GPL/AGPL/LGPL/CC-BY-NC/BSL/brak licencji = własny zamiennik albo odrzucenie.
Kod własny Andrzeja bez licencji traktowany jako własny (projekt potrzebuje
własnego pliku LICENSE — decyzja w rejestrze). Sekretów nie pobierano.

## Najważniejsze znaleziska spoza rejestru 70

- **NewGPT** (własne, prio 5, włączyć) — Kotlin/Compose, lokalne GGUF, pamięć/RAG, agenci, MCP: bezpośredni dawca rdzenia Chat+ (zgodne z paczką z intake).
- **Llamatik** (fork MIT, prio 5, włączyć) — Kotlin Multiplatform: llama.cpp + whisper.cpp; **local-llms-on-android** (MIT, prio 5) — lokalne LLM na Androidzie.
- Forki prio 5 referencja/zamiennik: pocketpal-ai, OGAM, ollama, oxproxion, PhoneClaw, mcp-context-forge, gallery, Kai, agent (agregator MCP), anything-llm, graphiti, llama_index; koncepcyjnie trafne, ale copyleft/bez licencji: maskan, saient, SillyTavern, locally-uncensored, Box, engram.
- Własne prio 4: Agent-Android, Agent-God-Level-Omega, Ageni-AI-mojealterego, AURELIS-AI, Android-AI-Studio, omega7-messenger, Omega-Studio, Codex-Android, Android-Agent-, Ed-AI.
- Zdecydowana większość forków (gry, robotyka, fizyka, kursy, datasety, ERP, SMS/tempmail) nie ma związku z czatem GGUF — odrzucone prio 1.

## Pełna tabela — 704 nowe repozytoria

| Repozytorium | Typ | Język | Rozmiar KB | Ostatni push | Licencja (API) | Kategoria | Decyzja | Prio | Uzasadnienie |
|---|---|---|---:|---|---|---|---|---:|---|
| agent | fork | TypeScript | 6025 | 2026-11-29 | Apache-2.0 | MCP | referencja | 5 | Agregator wielu serwerów MCP w jeden, wzorzec kluczowy |
| anything-llm | fork | JavaScript | 84918 | 2026-11-29 | MIT | czat | referencja | 5 | Local-first czat, RAG i agenci, wzorzec produktu |
| Box | fork | Kotlin | 73380 | 2026-11-29 | NOASSERTION | czat | własny zamiennik | 5 | Offline AI suite na Androida, licencja niejasna |
| Chat- | własne | Python | 11864 | 2026-12-30 | brak/nieustalona | czat | docelowe | 5 | Repo docelowe aplikacji Chat+ |
| engram | fork | TypeScript | 3238 | 2026-11-29 | NOASSERTION | pamięć | własny zamiennik | 5 | Trwała pamięć agentów MCP-native, licencja niejasna |
| gallery | fork | Kotlin | 14088 | 2026-11-29 | Apache-2.0 | inferencja GGUF | referencja | 5 | On-device ML/GenAI Google, modele lokalne Android |
| graphiti | fork | Python | 14023 | 2026-11-29 | Apache-2.0 | pamięć | referencja | 5 | Grafy wiedzy realtime dla agentów, pamięć temporalna |
| Kai | fork | Kotlin | 1614281 | 2026-11-29 | Apache-2.0 | czat | referencja | 5 | Kotlin, agent OpenClaw w kieszeni, ogromny fork |
| llama_index | fork | Python | 429454 | 2026-11-29 | MIT | pamięć | referencja | 5 | LlamaIndex: RAG i łączniki danych dla LLM |
| Llamatik | fork | Kotlin | 204309 | 2026-11-29 | MIT | inferencja GGUF | włączyć | 5 | Kotlin Multiplatform: llama.cpp, whisper.cpp, STT, obrazy |
| local-llms-on-android | fork | Kotlin | 129293 | 2026-11-29 | MIT | inferencja GGUF | włączyć | 5 | Lokalne LLM Android LiteRT/ONNX, czat offline |
| maid | fork | TypeScript | 78348 | 2026-11-29 | MIT | inferencja GGUF | referencja | 5 | Klient llama.cpp lokalnie; wzór UX i integracji modeli |
| maskan | fork | Kotlin | 5922 | 2026-11-29 | GPL-3.0 | czat | własny zamiennik | 5 | Android czat multi-provider BYOK; GPL, pisać własny |
| mcp-context-forge | fork | — | 458846 | 2026-10-08 | Apache-2.0 | MCP | referencja | 5 | Gateway i rejestr MCP; wzór proxy dla Chat+ |
| NewGPT | własne | Kotlin | 6694 | 2026-12-27 | brak/nieustalona | inferencja GGUF | włączyć | 5 | Kotlin Compose, lokalne GGUF, pamięć, agenci, MCP |
| OGAM | fork | TypeScript | 202516 | 2026-09-12 | MIT | inferencja GGUF | referencja | 5 | Offline GGUF, wizja i głos na telefonie; kluczowy wzór |
| ollama | fork | Go | 64660 | 2026-09-12 | MIT | inferencja GGUF | referencja | 5 | Silnik lokalnych LLM; wzór API i zarządzania modelami |
| oxproxion | fork | — | 16689 | 2026-09-06 | Apache-2.0 | czat | referencja | 5 | Android klient LLM; bezpośredni wzór dla Chat+ |
| PhoneClaw | fork | — | 132525 | 2026-08-06 | Apache-2.0 | agenci | referencja | 5 | Runtime agentów on-device na telefonie; bardzo trafne |
| pocketpal-ai | fork | — | 51476 | 2026-09-04 | MIT | inferencja GGUF | referencja | 5 | LLM bezpośrednio na telefonie; kluczowy wzór mobilny |
| Rivo-Agent-Application | fork | — | 11059 | 2026-09-05 | MIT | inferencja GGUF | referencja | 5 | Mobilny asystent GGUF local-first; bezpośredni wzór |
| saient | fork | — | 34212 | 2026-08-31 | brak/nieustalona | inferencja GGUF | własny zamiennik | 5 | Mobilne AI on-device czat i obraz; brak licencji |
| Uncensored-Local-AI-Multiplatform | fork | — | 413 | 2026-05-21 | brak/nieustalona | inferencja GGUF | własny zamiennik | 5 | Flutter GGUF offline Android; brak licencji |
| activepieces | fork | TypeScript | 499476 | 2026-11-29 | NOASSERTION | MCP | własny zamiennik | 4 | Automatyzacje i ~400 MCP, licencja niejasna |
| Ageni-AI-mojealterego | własne | Python | 510 | 2026-11-29 | brak/nieustalona | agenci | włączyć | 4 | 191 agentów, wspólny runtime i policy gateway |
| Agent-Android | własne | TypeScript | 41 | 2026-11-29 | brak/nieustalona | MCP | włączyć | 4 | Serwer MCP, skills, plugin, bramki zatwierdzania |
| agent-framework | fork | Python | 114565 | 2026-11-29 | MIT | agenci | referencja | 4 | Framework orkiestracji agentów Microsoftu, wzorce Python/.NET |
| Agent-God-Level-Omega | własne | JavaScript | 2043 | 2026-11-29 | brak/nieustalona | agenci | włączyć | 4 | Wbudowane MCP, głos, bramki bezpieczeństwa agentów |
| agenticSeek | fork | Python | 26205 | 2026-11-29 | GPL-3.0 | agenci | własny zamiennik | 4 | Lokalny autonomiczny agent bez API, GPL |
| agents-voice | fork | Python | 23836 | 2026-11-29 | Apache-2.0 | głos | referencja | 4 | Framework agentów głosowych realtime, LiveKit |
| agentskills | fork | Python | 744 | 2026-11-29 | Apache-2.0 | agenci | referencja | 4 | Specyfikacja Agent Skills, format do przyjęcia |
| Android-Agent- | własne | Python | 121 | 2026-11-29 | brak/nieustalona | agenci | włączyć | 4 | Agent Android Python, wymaga audytu modułów |
| Android-AI-Studio | własne | Python | 393 | 2026-11-29 | brak/nieustalona | wizja | włączyć | 4 | Compose, FastAPI i ComfyUI, generacja obrazu wideo |
| AURELIS-AI | własne | TypeScript | 708 | 2026-11-29 | NOASSERTION | czat | włączyć | 4 | Streaming czatu, historia, dokumenty, premium UI |
| autogen | fork | Python | 121156 | 2026-11-29 | CC-BY-4.0 | agenci | referencja | 4 | Framework agentowy Microsoftu, wzorce rozmów agentów |
| awesome-mcp-servers | fork | — | 411872 | 2026-11-29 | MIT | dokumentacja | referencja | 4 | Katalog serwerów MCP, źródło integracji |
| bisheng | fork | Python | 151380 | 2026-11-29 | Apache-2.0 | pamięć | referencja | 4 | Platforma LLM: RAG, agenci, workflow, wzorce |
| breeze-tts | fork | Python | 139 | 2026-11-29 | Apache-2.0 | głos | referencja | 4 | Inferencja TTS Breeze 2 w PyTorch |
| claude-code-android | fork | Shell | 2798 | 2026-11-29 | MIT | agenci | referencja | 4 | Claude Code na Androidzie przez Termux/AVF |
| codex | fork | Rust | 314757 | 2026-11-29 | Apache-2.0 | agenci | referencja | 4 | Agent kodujący terminalowy OpenAI, wzorce harnessu |
| Codex-Android | własne | Kotlin | 251 | 2026-11-29 | brak/nieustalona | narzędzia | włączyć | 4 | Kotlin Compose, GitHub i workspace agenta kodującego |
| crewAI | fork | Python | 255776 | 2026-11-29 | MIT | agenci | referencja | 4 | Orkiestracja agentów rolowych, wzorce zadań |
| DesktopCommanderMCP | fork | TypeScript | 67827 | 2026-11-29 | MIT | MCP | referencja | 4 | MCP terminala i plików, wzorzec narzędzi lokalnych |
| dify | fork | TypeScript | 296407 | 2026-11-29 | NOASSERTION | agenci | własny zamiennik | 4 | Workflow agentowe i RAG, licencja niejasna |
| Ed-AI | własne prywatne | Python | 43668 | 2026-11-29 | brak/nieustalona | agenci | referencja | 4 | Bardzo duży własny kod AI, audyt modułów |
| elevenlabs-android | fork | Kotlin | 559 | 2026-11-29 | MIT | głos | włączyć | 4 | Oficjalny Kotlin SDK ElevenLabs, TTS/STT chmurowe |
| elevenlabs-mcp | fork | Python | 579 | 2026-11-29 | MIT | MCP | referencja | 4 | Oficjalny MCP ElevenLabs TTS/STT |
| enklayve | fork | Rust | 1337 | 2026-11-29 | MIT | inferencja GGUF | referencja | 4 | Lokalny asystent llama.cpp/Qwen, dokumentowa inteligencja |
| episodic-memory | fork | TypeScript | 1293 | 2026-11-29 | MIT | pamięć | referencja | 4 | Pamięć epizodyczna agentów, model do portu |
| ext-skills | fork | MDX | 169 | 2026-11-29 | Apache-2.0 | MCP | referencja | 4 | Skille przez prymitywy MCP, specyfikacja |
| FastGPT | fork | TypeScript | 460216 | 2026-11-29 | NOASSERTION | pamięć | własny zamiennik | 4 | Platforma wiedzy RAG na LLM, licencja niejasna |
| firecrawl-mcp-server | fork | JavaScript | 4322 | 2026-11-29 | MIT | MCP | referencja | 4 | MCP scrapingu i wyszukiwania sieciowego |
| github-mcp-server | fork | Go | 35972 | 2026-11-29 | MIT | MCP | referencja | 4 | Oficjalny serwer MCP GitHuba, integracja narzędziowa |
| gpt_mobile | fork | Kotlin | 8999 | 2026-11-29 | GPL-3.0 | czat | własny zamiennik | 4 | Android czat multi-LLM BYOK, GPL |
| graphify | fork | Python | 12399 | 2026-11-29 | Apache-2.0 | pamięć | referencja | 4 | Kod i dokumenty w graf wiedzy, RAG |
| honcho | fork | Python | 22184 | 2026-11-29 | AGPL-3.0 | pamięć | własny zamiennik | 4 | Biblioteka pamięci agentów stanowych, AGPL |
| layla-sdk | fork | TypeScript | 151291 | 2026-11-29 | Apache-2.0 | czat | referencja | 4 | SDK mini-aplikacji Layla, lokalny czat Android |
| Librechat-Mobile | fork | Kotlin | 64385 | 2026-11-29 | MIT | czat | włączyć | 4 | Kotlin/Compose klient LibreChat, komponenty UI czatu |
| Local-Diffusion | fork | Dart | 59670 | 2026-11-29 | Apache-2.0 | wizja | referencja | 4 | Stable Diffusion/FLUX lokalnie na telefonie |
| local-dream | fork | Kotlin | 14607 | 2026-11-29 | NOASSERTION | wizja | własny zamiennik | 4 | SD na Androidzie Snapdragon NPU, licencja niejasna |
| locally-uncensored | fork | TypeScript | 32146 | 2026-11-29 | AGPL-3.0 | czat | własny zamiennik | 4 | Lokalne studio czatu i agentów; AGPL wyklucza włączenie |
| lucidrag | fork | C# | 168150 | 2026-11-29 | Unlicense | pamięć | referencja | 4 | Pełny RAG z GraphRAG; wzór architektury pamięci |
| mcp-toolbox | fork | — | 1439400 | 2026-10-08 | Apache-2.0 | MCP | referencja | 4 | Serwer MCP do baz danych; wzór narzędzi danych |
| milvus | fork | — | 255671 | 2026-09-12 | Apache-2.0 | pamięć | referencja | 4 | Baza wektorowa pod RAG; za ciężka do APK |
| Omega-Studio | własne | Python | 6300 | 2026-11-15 | Apache-2.0 | narzędzia | włączyć | 4 | Backend Python, pamięć, plan llama.cpp, Apache |
| omega7-messenger | własne | Kotlin | 307 | 2026-09-19 | brak/nieustalona | czat | włączyć | 4 | Kotlin, Keystore, AES, biometria, parowanie QR |
| OmniVoice | fork | — | 1187 | 2026-09-07 | Apache-2.0 | głos | referencja | 4 | Klonowanie głosu TTS 600+ języków; model zewnętrzny |
| open-router-android-client | fork | — | 4006 | 2026-02-16 | MIT | czat | włączyć | 4 | Klient Android OpenRouter; kod do adaptacji z atrybucją |
| OpenVoice | fork | — | 3944 | 2025-04-19 | MIT | głos | referencja | 4 | Natychmiastowe klonowanie głosu; model zewnętrzny |
| phidata | fork | — | 59290 | 2026-09-11 | Apache-2.0 | agenci | referencja | 4 | Asystenci z pamięcią, wiedzą i narzędziami; wzór frameworka |
| ragflow | fork | — | 165191 | 2026-09-11 | Apache-2.0 | pamięć | referencja | 4 | Silnik RAG z agentami; wzór pipeline dokumentów |
| reor | fork | — | 98281 | 2025-05-13 | AGPL-3.0 | pamięć | własny zamiennik | 4 | Lokalna baza wiedzy AI; AGPL, własna implementacja |
| rust-sdk | fork | Rust | 3284 | 2026-09-12 | NOASSERTION | MCP | własny zamiennik | 4 | Oficjalny SDK MCP; licencja nieustalona w API |
| sannabotapp | fork | — | 38543 | 2026-03-27 | brak/nieustalona | głos | własny zamiennik | 4 | Głosowy asystent Android sterujący telefonem; brak licencji |
| SillyTavern | fork | — | 215405 | 2026-09-07 | AGPL-3.0 | czat | własny zamiennik | 4 | Frontend LLM dla power userów; AGPL wyklucza włączenie |
| stable-diffusion.cpp | fork | — | 163709 | 2026-09-23 | MIT | wizja | włączyć | 4 | Inferencja dyfuzji C/C++; osadzalna biblioteka natywna |
| sugar | fork | — | 2238 | 2026-08-24 | NOASSERTION | pamięć | własny zamiennik | 4 | Trwała pamięć agentów local-first; licencja nieustalona |
| THOR-AI | fork | — | 114263 | 2026-10-12 | MIT | czat | referencja | 4 | Android BYOK LLM z agentami; trafny wzór |
| ToolNeuron | fork | — | 1019414 | 2026-05-18 | MIT | inferencja GGUF | referencja | 4 | On-device AI Android, prywatność; trafny wzór |
| Uncensored-Local-Studio | fork | — | 4088 | 2026-08-29 | MIT | inferencja GGUF | referencja | 4 | Studio GGUF i TTS desktop; wzór funkcji lokalnych |
| unsloth | fork | Python | 200631 | 2026-09-12 | Apache-2.0 | inferencja GGUF | referencja | 4 | Trening i uruchamianie LLM, wsparcie GGUF; desktop |
| VoxCPM | fork | — | 4120 | 2026-09-02 | Apache-2.0 | głos | referencja | 4 | Wielojęzyczny TTS i klonowanie; model zewnętrzny |
| ZeroAI | fork | — | 22870 | 2026-06-11 | NOASSERTION | agenci | własny zamiennik | 4 | Agent Android Kotlin+Rust UniFFI; licencja nieustalona |
| zeroclaw | fork | — | 239803 | 2026-10-09 | Apache-2.0 | agenci | referencja | 4 | Lekka infrastruktura osobistego asystenta AI |
| 500-AI-Agents-Projects | fork | Python | 1732 | 2026-11-29 | MIT | agenci | referencja | 3 | Katalog przypadków użycia agentów, inspiracja funkcji |
| Aether-Photo-Video- | własne | Python | 497 | 2026-11-29 | brak/nieustalona | wizja | włączyć | 3 | Przetwarzanie foto i wideo w Pythonie |
| AgentGPT | fork | TypeScript | 84684 | 2026-11-29 | GPL-3.0 | agenci | własny zamiennik | 3 | Autonomiczni agenci w przeglądarce, GPL |
| agents | fork | Python | 4838 | 2026-11-29 | MIT | agenci | referencja | 3 | Marketplace pluginów agentowych, wzorce skilli |
| Agents-for-Humans-Hackathon | własne | Python | 191 | 2026-11-29 | MIT | agenci | włączyć | 3 | Agenci Python MIT z hackathonu |
| aider | fork | Python | 140383 | 2026-11-29 | Apache-2.0 | agenci | referencja | 3 | Agent kodujący w terminalu, wzorce edycji plików |
| aihub | fork | Kotlin | 15636 | 2026-11-29 | GPL-3.0 | czat | własny zamiennik | 3 | Kotlin, agregator asystentów WebView, GPL |
| alexandria-audiobook | fork | Python | 124840 | 2026-11-29 | MIT | głos | referencja | 3 | Audiobooki multi-voice, klonowanie głosu, TTS |
| amplio | fork | Go | 1768 | 2026-11-29 | Apache-2.0 | agenci | referencja | 3 | Lekki harness agentów długodystansowych w Go |
| anx-reader | fork | Dart | 143256 | 2026-11-29 | MIT | narzędzia | referencja | 3 | Czytnik e-booków z AI, import dokumentów RAG |
| artemis | fork | Python | 26601 | 2026-11-29 | Apache-2.0 | agenci | referencja | 3 | Automatyzacja Androida językiem naturalnym, wzorce narzędzi |
| AutoAgent | fork | Python | 172749 | 2026-11-29 | MIT | agenci | referencja | 3 | Zero-code framework agentów LLM |
| AutoGPT | fork | Python | 305689 | 2026-11-29 | NOASSERTION | agenci | własny zamiennik | 3 | Klasyczny autonomiczny agent, licencja niejasna |
| awesome-agent-skills | fork | — | 713 | 2026-11-29 | MIT | dokumentacja | referencja | 3 | Katalog skilli agentowych do przeglądu |
| awesome-free-llm-apis | fork | JavaScript | 328 | 2026-11-29 | CC0-1.0 | dokumentacja | referencja | 3 | Lista darmowych API LLM, opcja chmurowa |
| awesome-opensource-ai | fork | — | 10 | 2026-11-29 | CC0-1.0 | dokumentacja | referencja | 3 | Katalog LLM, pamięci, RAG, inferencji lokalnej |
| bark | fork | Jupyter Notebook | 2610 | 2026-11-29 | MIT | głos | referencja | 3 | Generatywny model audio/TTS Suno, ciężki |
| book-to-skill | fork | Python | 1666 | 2026-11-29 | MIT | narzędzia | referencja | 3 | PDF książki na skill agenta, przydatny import |
| CALL-E-Your-Code-Is-Calling-Hacktown | własne | TypeScript | 445 | 2026-11-29 | brak/nieustalona | głos | referencja | 3 | Połączenia głosowe TypeScript z hackathonu |
| ChatDev | fork | Python | 145423 | 2026-11-29 | Apache-2.0 | agenci | referencja | 3 | Multi-agentowa współpraca deweloperska, wzorce ról |
| chathub | fork | TypeScript | 4947 | 2026-11-29 | GPL-3.0 | czat | własny zamiennik | 3 | Klient czatu LLM, GPL, tylko wzorce UI |
| chrome-devtools-mcp | fork | TypeScript | 8861 | 2026-11-29 | Apache-2.0 | MCP | referencja | 3 | MCP DevTools Chrome dla agentów kodujących |
| Cisza | własne | Kotlin | 1191 | 2026-12-16 | AGPL-3.0 | czat | własny zamiennik | 3 | AGPL i SimpleX: tylko wzorce prywatności, własna implementacja |
| compose-multiplatform | fork | Kotlin | 192727 | 2026-11-29 | Apache-2.0 | narzędzia | włączyć | 3 | Compose Multiplatform Apache, baza UI aplikacji |
| computer-use-linux | fork | Rust | 684 | 2026-11-29 | MIT | MCP | referencja | 3 | Sterowanie pulpitem Linux przez MCP |
| deep-research-agent | fork | TypeScript | 166 | 2026-11-29 | brak/nieustalona | agenci | własny zamiennik | 3 | Multi-agentowy deep research, brak licencji |
| Duix-Mobile | fork | C++ | 397789 | 2026-11-29 | NOASSERTION | wizja | własny zamiennik | 3 | Awatar realtime mobilny, licencja niejasna, ciężki |
| element-x-android | fork | Kotlin | 119196 | 2026-11-29 | AGPL-3.0 | czat | własny zamiennik | 3 | Matrix messenger Kotlin/Compose, AGPL, wzorce czatu |
| elevenlabs-python | fork | Python | 7676 | 2026-11-29 | MIT | głos | referencja | 3 | Python SDK ElevenLabs, narzędzia głosowe |
| example-remote-server | fork | TypeScript | 1023 | 2026-11-29 | MIT | MCP | referencja | 3 | Przykładowy serwer MCP do testów klienta |
| firecrawl | fork | TypeScript | 90351 | 2026-11-29 | AGPL-3.0 | narzędzia | własny zamiennik | 3 | Scraping sieci dla kontekstu LLM, AGPL |
| Flowise | fork | TypeScript | 62169 | 2026-11-29 | NOASSERTION | agenci | własny zamiennik | 3 | Wizualne budowanie agentów, licencja niejasna |
| future-agi | fork | Python | 124188 | 2026-11-29 | Apache-2.0 | agenci | referencja | 3 | Ewaluacja i obserwowalność agentów LLM |
| gemini-notebook-mcp-cli | fork | Python | 4558 | 2026-11-29 | MIT | MCP | referencja | 3 | MCP i CLI do Gemini Notebook |
| git-mcp | fork | TypeScript | 30423 | 2026-11-29 | Apache-2.0 | MCP | referencja | 3 | Zdalny MCP dokumentacji repozytoriów GitHub |
| Gra-dla-par | własne | Kotlin | 654 | 2026-12-30 | brak/nieustalona | gry | referencja | 3 | Compose UI premium i bot LLM do ponownego użycia |
| ImandraX-DGM- | własne prywatne | Python | 1024 | 2026-11-29 | brak/nieustalona | agenci | referencja | 3 | Prywatny system agentowy DGM do audytu |
| InvokeAI | fork | Python | 314817 | 2026-11-29 | Apache-2.0 | wizja | referencja | 3 | Silnik Stable Diffusion, desktopowy, wzorce generacji |
| ivr-llm | fork | Python | 34602 | 2026-11-29 | brak/nieustalona | głos | własny zamiennik | 3 | IVR z LLM po nazwie, brak licencji i opisu |
| JARVIS-2.0 | fork | JavaScript | 115 | 2026-11-29 | brak/nieustalona | czat | własny zamiennik | 3 | Asystent AI na Androida, brak licencji |
| JARVIS-Omega-Infinity | własne | Python | 356 | 2026-11-29 | brak/nieustalona | agenci | referencja | 3 | Katalog i orkiestracja agentów, głównie blueprint |
| jetpack-camera-app | fork | Kotlin | 5179 | 2026-11-29 | Apache-2.0 | wizja | referencja | 3 | CameraX/Compose referencja aparatu Google |
| kernel-browser-automation-starter | własne | TypeScript | 169 | 2026-11-29 | MIT | narzędzia | referencja | 3 | Automatyzacja przeglądarki jako narzędzie agenta, MIT |
| llm-graph-builder | fork | Jupyter Notebook | 54397 | 2026-11-29 | Apache-2.0 | pamięć | referencja | 3 | Budowa grafów Neo4j z tekstu przez LLM |
| MahaTTS | fork | Python | 100 | 2026-11-29 | Apache-2.0 | głos | referencja | 3 | Model TTS Apache; ocenić jakość i rozmiar |
| mobile-ai-agents | fork | — | 674 | 2026-09-02 | MIT | agenci | referencja | 3 | Skille i workflow agentów mobilnych; materiał pomocniczy |
| n8n | fork | TypeScript | 426342 | 2026-09-12 | NOASSERTION | narzędzia | własny zamiennik | 3 | Automatyzacja workflow z AI; fair-code, nie włączać |
| Nebius-x-NVIDIA-Global-AI-Hackathon | własne | Python | 75 | 2026-09-08 | Apache-2.0 | inferencja GGUF | referencja | 3 | Inferencja GPU NVIDIA, Apache, wzorce wydajności |
| nightmare-mobile | fork | — | 162429 | 2026-11-01 | NOASSERTION | wizja | własny zamiennik | 3 | Dyfuzja obrazu on-device Android; licencja nieustalona |
| notebooklm-mcp | fork | — | 60 | 2026-09-10 | MIT | MCP | referencja | 3 | Serwer MCP NotebookLM; wzór researchu z cytatami |
| ODYN-Diffusion-Android | własne | Dart | 108 | 2026-10-09 | brak/nieustalona | wizja | referencja | 3 | Dyfuzja obrazu Android w Dart |
| Omega-Hypercore | własne prywatne | Python | 590 | 2026-11-24 | brak/nieustalona | narzędzia | referencja | 3 | Rdzeń Omega prywatny, możliwa infrastruktura agentów |
| OMEGA-X | własne | Python | 246 | 2026-11-13 | MIT | agenci | referencja | 3 | System Omega MIT, wzorce agentowe |
| OMEGA-X-ANDROID-SECURITY-ABSOLUTE-FRONTIER-2026-2027- | własne prywatne | Python | 805 | 2026-12-23 | brak/nieustalona | narzędzia | referencja | 3 | Wzorce bezpieczeństwa Android do selektywnego przejęcia |
| omega-x-neuromesh | własne | C++ | 193 | 2026-09-19 | MIT | narzędzia | referencja | 3 | Governance i bezpieczeństwo C++, MIT |
| OmniMAS-Advanced | własne | Kotlin | 41 | 2026-10-04 | brak/nieustalona | agenci | włączyć | 3 | Multi-agent Kotlin, mały rdzeń do przejęcia |
| openai-cookbook | fork | — | 962737 | 2026-09-03 | MIT | dokumentacja | referencja | 3 | Przykłady API OpenAI; materiał dokumentacyjny |
| opencode | fork | — | 309508 | 2026-06-03 | MIT | agenci | referencja | 3 | Agent kodujący open source; wzór pętli agenta |
| OpenCodeEnterprise | własne | JavaScript | 276 | 2026-06-26 | brak/nieustalona | narzędzia | referencja | 3 | Agent kodujący JavaScript, wzorce narzędzi |
| OpenHands | fork | TypeScript | 305150 | 2026-09-12 | MIT | agenci | referencja | 3 | Rozwój wspierany AI; wzór agentów kodujących |
| openinterpreter | fork | — | 273238 | 2026-09-09 | Apache-2.0 | agenci | referencja | 3 | Agent kodujący dla otwartych modeli; wzór narzędzi |
| OpenLLM | fork | — | 42806 | 2026-09-07 | Apache-2.0 | inferencja GGUF | referencja | 3 | LLM jako API OpenAI-compatible; strona serwerowa |
| packages | fork | — | 10688 | 2026-09-05 | MIT | głos | referencja | 3 | SDK ElevenLabs Agents TypeScript; integracja głosowa chmurowa |
| Procesor-neuronowy | własne prywatne | C++ | 326 | 2026-12-02 | brak/nieustalona | inne | referencja | 3 | Natywny rdzeń C++ i kontrakty wejścia multimodalnego |
| promptfoo | fork | — | 731609 | 2026-09-08 | MIT | narzędzia | referencja | 3 | Testy promptów, agentów i RAG; narzędzie deweloperskie |
| RayCodes_Breeze_TTS_2 | fork | — | 3 | 2026-09-01 | brak/nieustalona | głos | własny zamiennik | 3 | Lokalny TTS z klonowaniem; brak licencji |
| ride-voice-agent | fork | Python | 157 | 2026-09-19 | brak/nieustalona | głos | własny zamiennik | 3 | Agent głosowy z narzędziami lokalnymi; brak licencji |
| sim | fork | — | 659722 | 2026-09-12 | Apache-2.0 | agenci | referencja | 3 | Workspace budowy agentów i workflow; wzór UI |
| simplex-chat | fork | — | 453028 | 2026-09-03 | AGPL-3.0 | czat | własny zamiennik | 3 | Wkład: czat; licencja restrykcyjna/brak, pisać własny odpowiednik |
| Stable-Diffusion-KMP | fork | — | 81910 | 2026-09-04 | AGPL-3.0 | wizja | własny zamiennik | 3 | Klient Stable Diffusion Android/iOS; AGPL |
| substrate | fork | — | 37516 | 2026-10-07 | Apache-2.0 | agenci | referencja | 3 | Rdzeń systemu agentów; ocenić architekturę |
| sugar-mcp | fork | — | 251 | 2026-08-26 | MIT | MCP | referencja | 3 | Serwer MCP pamięci; zweryfikować zakres przed użyciem |
| SuperAGI | fork | — | 63451 | 2025-01-22 | MIT | agenci | referencja | 3 | Framework autonomicznych agentów; wzór orkiestracji |
| TaskingAI | fork | — | 17147 | 2024-12-02 | Apache-2.0 | agenci | referencja | 3 | Platforma aplikacji AI-native; wzór architektury |
| termux-app | fork | Java | 4870 | 2026-09-12 | NOASSERTION | narzędzia | własny zamiennik | 3 | Terminal Android; wzór środowiska Python, licencja nieustalona |
| tortoise-tts | fork | — | 55498 | 2024-11-19 | Apache-2.0 | głos | referencja | 3 | TTS wielogłosowy; ciężki model, tylko referencja |
| transformers | fork | — | 425799 | 2026-09-12 | Apache-2.0 | inferencja GGUF | referencja | 3 | Biblioteka modeli ML; za ciężka do APK |
| tuskbot | fork | Go | 12766 | 2026-02-27 | MIT | agenci | referencja | 3 | Osobisty asystent AI; wzór architektury bota |
| Unthinkable-AI- | własne | Python | 577 | 2026-10-23 | brak/nieustalona | agenci | referencja | 3 | System AI Python do audytu agentów |
| USB-Uncensored-LLM | fork | — | 158 | 2026-06-06 | brak/nieustalona | inferencja GGUF | własny zamiennik | 3 | Przenośne lokalne LLM; brak licencji, tylko koncepcja |
| voice-builder | fork | — | 502 | 2024-07-22 | Apache-2.0 | głos | referencja | 3 | Narzędzie budowy głosów TTS; ocenić przydatność |
| VoxCPM2_portable | fork | — | 551 | 2026-09-07 | brak/nieustalona | głos | własny zamiennik | 3 | Wkład: głos; licencja restrykcyjna/brak, pisać własny odpowiednik |
| ACE-Step-1.5 | fork | Python | 13483 | 2026-11-29 | MIT | głos | referencja | 2 | Lokalna generacja muzyki, nie TTS/STT |
| acme | fork | Python | 7090 | 2026-11-29 | Apache-2.0 | agenci | referencja | 2 | RL i agenci badawczy, słaby związek mobilny |
| actions | fork | JavaScript | 123 | 2026-11-29 | MIT | MCP | referencja | 2 | Akcje CI dla repozytoriów MCP, pomocnicze |
| AETHERIS-Abliterated- | własne | Python | 75 | 2026-11-29 | brak/nieustalona | inferencja GGUF | referencja | 2 | Model abliterated, wymaga polityki bezpieczeństwa |
| agent-command-center-sdk | fork | Python | 60168 | 2026-11-29 | Apache-2.0 | agenci | referencja | 2 | SDK centrum agentów, głównie chmurowe |
| agent-evaluation-lab | fork | Python | 3718 | 2026-11-29 | Apache-2.0 | agenci | referencja | 2 | Ewaluacja multi-agentów w chmurze Google |
| agent-learning-kit | fork | Python | 41362 | 2026-11-29 | Apache-2.0 | agenci | referencja | 2 | Ewaluacja i symulacja workflow agentów |
| agent-opt | fork | Python | 26403 | 2026-11-29 | Apache-2.0 | agenci | referencja | 2 | Optymalizacja workflow agentów, badawcze |
| agent-starter-pack | fork | Python | 31915 | 2026-11-29 | Apache-2.0 | agenci | referencja | 2 | Szablony agentów Google Cloud, nie Android |
| agentic-ai-hack | fork | Jupyter Notebook | 3285 | 2026-11-29 | MIT | nauka | referencja | 2 | Hackathon multi-agentów Azure, materiał edukacyjny |
| Agentic-Cinema-The-Blockbuster-Hackathon | własne | Python | 45 | 2026-11-29 | brak/nieustalona | agenci | referencja | 2 | Agenci filmowi, słaby związek z czatem |
| AI-Email-Reply-Generator | fork | JavaScript | 57 | 2026-11-29 | MIT | narzędzia | referencja | 2 | Generator odpowiedzi e-mail Gemini, funkcja poboczna |
| AI-Rental-Hunter | własne | Python | 52 | 2026-11-29 | brak/nieustalona | agenci | referencja | 2 | Agent wyszukiwania, wzorzec narzędzi i rankingu |
| All-Virtual-Phone-Voip | własne | Python | 44 | 2026-11-29 | brak/nieustalona | głos | referencja | 2 | VoIP i wirtualny telefon, wzorce połączeń |
| Android | fork | Kotlin | 202722 | 2026-11-29 | Apache-2.0 | czat | referencja | 2 | Przeglądarka DuckDuckGo Android, wzorce prywatności |
| arcface-tf2 | fork | Python | 115 | 2026-11-29 | MIT | wizja | referencja | 2 | Rozpoznawanie twarzy ArcFace, prywatność i ciężar |
| awesome-gpt-image-2-API-and-Prompts | fork | Python | 275183 | 2026-11-29 | CC0-1.0 | dokumentacja | referencja | 2 | Lista/materiał poglądowy, tylko przegląd |
| awesome-phone-call-agents | fork | TypeScript | 47838 | 2026-11-29 | MIT | głos | referencja | 2 | Skille agentów telefonicznych, niszowe |
| awesome-voip | fork | — | 73 | 2026-11-29 | MIT | dokumentacja | referencja | 2 | Lista VoIP/SIP, poboczna dla głosu |
| Azure-mcp | fork | — | 2102 | 2026-11-29 | MIT | MCP | referencja | 2 | Serwer MCP Azure, tylko chmura Microsoftu |
| babyagi | fork | Python | 534 | 2026-11-29 | brak/nieustalona | agenci | własny zamiennik | 2 | Historyczny agent zadaniowy, brak licencji |
| baresip-studio | fork | Kotlin | 8080 | 2026-11-29 | BSD-3-Clause | głos | referencja | 2 | Klient SIP Android BSD, VoIP nie TTS |
| Beautiful-Life- | własne prywatne | Python | 1875 | 2026-11-29 | brak/nieustalona | inne | referencja | 2 | Duże prywatne repo Python, niejasny zakres |
| bolt.diy | fork | TypeScript | 12938 | 2026-11-29 | MIT | agenci | referencja | 2 | Generowanie aplikacji dowolnym LLM, webowe |
| budibase | fork | TypeScript | 596628 | 2026-11-29 | NOASSERTION | agenci | własny zamiennik | 2 | Platforma agentów i aplikacji, licencja niejasna |
| Cashiro | fork | Kotlin | 93100 | 2026-11-29 | AGPL-3.0 | inne | własny zamiennik | 2 | Finanse Android z AI on-device, AGPL |
| chappie-bot | fork | Python | 3839 | 2026-11-29 | MIT | czat | referencja | 2 | Bot WhatsApp, kanał zewnętrzny |
| ChatGPT-CodeReview | fork | JavaScript | 7208 | 2026-11-29 | ISC | narzędzia | referencja | 2 | Bot review kodu ChatGPT, funkcja poboczna |
| chatgpt-on-wechat | fork | Python | 15148 | 2026-11-29 | MIT | czat | referencja | 2 | Bot WeChat na OpenAI API, kanał obcy |
| Cinematic-Agents | własne | Python | 30 | 2026-11-29 | brak/nieustalona | agenci | referencja | 2 | Mali agenci filmowi, wzorce ról |
| cli | fork | Rust | 2292 | 2026-11-29 | MIT | głos | referencja | 2 | CLI agentów głosowych ElevenLabs |
| CodeFormer | fork | Python | 17733 | 2026-11-29 | NOASSERTION | wizja | własny zamiennik | 2 | Restoracja twarzy, licencja niejasna |
| codeql | fork | CodeQL | 451190 | 2026-11-29 | MIT | narzędzia | referencja | 2 | Analiza bezpieczeństwa kodu, ciężka, desktopowa |
| com.vadhod.apkextractor | fork | Kotlin | 8305 | 2026-11-29 | GPL-3.0 | narzędzia | własny zamiennik | 2 | Ekstraktor APK Kotlin/Compose offline, GPL |
| con-terminal | fork | Rust | 25986 | 2026-11-29 | MIT | agenci | referencja | 2 | Terminal z harnessem AI, desktopowy |
| Concat | fork | Rust | 61177 | 2026-11-29 | AGPL-3.0 | wizja | własny zamiennik | 2 | Edytor wideo local-first z MCP, AGPL |
| cookbooks | fork | Python | 58972 | 2026-11-29 | brak/nieustalona | dokumentacja | własny zamiennik | 2 | Przykłady Future AGI, brak licencji |
| Crypto | własne | Java | 49 | 2026-11-29 | brak/nieustalona | narzędzia | referencja | 2 | Kod kryptograficzny Java, wzorce bezpieczeństwa |
| Depth-Anything | fork | Python | 243616 | 2026-11-29 | Apache-2.0 | wizja | referencja | 2 | Estymacja głębi, ciężki model badawczy |
| Depth-Anything-3 | fork | Python | 22522 | 2026-11-29 | Apache-2.0 | wizja | referencja | 2 | Estymacja głębi v3, badawcza |
| Depth-Anything-V2 | fork | Python | 46264 | 2026-11-29 | Apache-2.0 | wizja | referencja | 2 | Estymacja głębi v2, badawcza |
| dgm | fork | Python | 7649 | 2026-11-29 | Apache-2.0 | agenci | referencja | 2 | Samodoskonalący się agenci, badawcze |
| Duix-Avatar | fork | C | 99463 | 2026-11-29 | NOASSERTION | wizja | własny zamiennik | 2 | Awatar cyfrowy offline, licencja niejasna |
| duix-skills | fork | Shell | 16179 | 2026-11-29 | NOASSERTION | wizja | własny zamiennik | 2 | Lip-sync wideo awatara, licencja niejasna |
| elevenlabs-js | fork | TypeScript | 8531 | 2026-11-29 | MIT | głos | referencja | 2 | JS SDK ElevenLabs, nie Android |
| elevenlabs-mcp-player | fork | TypeScript | 210 | 2026-11-29 | MIT | MCP | referencja | 2 | Odtwarzacz MCP ElevenLabs, pomocniczy |
| elevenlabs-n8n | fork | TypeScript | 255 | 2026-11-29 | MIT | głos | referencja | 2 | Węzeł n8n TTS/STT ElevenLabs |
| Email-Generator-Using-Langchain-Flask | fork | Python | 29 | 2026-11-29 | MIT | narzędzia | referencja | 2 | LangChain Flask e-maile, przykład integracji |
| examples | fork | TypeScript | 42651 | 2026-11-29 | MIT | dokumentacja | referencja | 2 | Przykłady, prawdopodobnie MCP, do weryfikacji |
| exiftool | fork | Perl | 53011 | 2026-11-29 | GPL-3.0 | narzędzia | własny zamiennik | 2 | Metadane plików, GPL, ewentualny import zdjęć |
| fdroidclient | fork | Kotlin | 61136 | 2026-11-29 | GPL-3.0 | narzędzia | własny zamiennik | 2 | Klient F-Droid Kotlin, GPL, dystrybucja |
| FENG-LABORATORY | własne | Python | 370 | 2026-11-29 | NOASSERTION | inne | referencja | 2 | Laboratorium o niejasnym związku, do audytu |
| free-claude-code | fork | Python | 10847 | 2026-11-29 | MIT | agenci | referencja | 2 | Darmowy dostęp do agentów kodujących, ryzyko ToS |
| futureagi-mcp-vscode | fork | TypeScript | 35 | 2026-11-29 | MIT | MCP | referencja | 2 | MCP ewaluacji AI w VS Code |
| futureagi-sdk | fork | Python | 25471 | 2026-11-29 | Apache-2.0 | narzędzia | referencja | 2 | SDK ewaluacji i guardrails LLM |
| G0DM0D3 | fork | TypeScript | 908 | 2026-11-29 | AGPL-3.0 | czat | własny zamiennik | 2 | Czat AI bez ograniczeń, AGPL, niszowy |
| GameDev-MCP-Server | fork | C# | 8174 | 2026-11-29 | Apache-2.0 | MCP | referencja | 2 | MCP silników gier, wzorzec protokołu |
| geminiAssist | fork | Java | 1532 | 2026-11-29 | GPL-3.0 | czat | własny zamiennik | 2 | WebView wrapper Gemini, GPL, płytki |
| Giant-Music-Transformer | fork | Python | 16540 | 2026-11-29 | Apache-2.0 | głos | referencja | 2 | Audio/głos pobocznie, sprawdzić przydatność TTS/STT |
| Godot-AI-Tools-Template | fork | Python | 76 | 2026-11-29 | Apache-2.0 | MCP | referencja | 2 | Szablon narzędzi MCP Godot, wzorzec |
| google-analytics-mcp | fork | Python | 103 | 2026-11-29 | Apache-2.0 | MCP | referencja | 2 | MCP Google Analytics, niszowa integracja |
| Googleskills | fork | Python | 1213 | 2026-11-29 | Apache-2.0 | agenci | referencja | 2 | Skille agentowe produktów Google |
| gptAssist | fork | Java | 622 | 2026-11-29 | GPL-3.0 | czat | własny zamiennik | 2 | WebView wrapper ChatGPT, GPL, płytki |
| graph-of-thoughts | fork | Python | 15033 | 2026-11-29 | NOASSERTION | agenci | własny zamiennik | 2 | Rozumowanie grafowe LLM, badawcze, licencja niejasna |
| hermesclaw | fork | Python | 1871 | 2026-11-29 | MIT | agenci | referencja | 2 | Hermes i OpenClaw na WeChat, kanał obcy |
| huggingassist | fork | Java | 708 | 2026-11-29 | GPL-3.0 | czat | własny zamiennik | 2 | WebView wrapper HuggingChat, GPL, płytki |
| IBM-Cloud-automation | własne prywatne | Python | 397 | 2026-11-29 | MIT | narzędzia | referencja | 2 | Automatyzacja chmury, MIT, słaby związek mobilny |
| jax | fork | Python | 191363 | 2026-11-29 | Apache-2.0 | narzędzia | referencja | 2 | JAX obliczenia ML, nie inferencja Android |
| Kalynt | fork | TypeScript | 8739 | 2026-11-29 | AGPL-3.0 | agenci | własny zamiennik | 2 | Lokalne IDE AI szyfrowane, AGPL, desktop |
| Kartografia-zmys-w | własne | Kotlin | 25 | 2026-11-29 | brak/nieustalona | wizja | referencja | 2 | Mały moduł Kotlin o zmysłach i mapowaniu |
| Kryfo | fork | Dart | 245410 | 2026-11-29 | GPL-3.0 | czat | własny zamiennik | 2 | Komunikator Tor Dart, GPL, inny stos |
| Magnetic-Zero | własne | Python | 557 | 2026-11-29 | CC-BY-4.0 | inne | referencja | 2 | Niejasny związek, licencja CC-BY wymaga sprawdzenia |
| mojealterego | własne | Python | 180 | 2026-12-01 | NOASSERTION | inne | referencja | 2 | Repo profilowe, możliwy katalog projektów |
| Nem-master | własne | C# | 711 | 2026-12-24 | brak/nieustalona | inne | referencja | 2 | Duże repo C# bez opisu, wymaga audytu |
| Nowe-projekty | własne | TypeScript | 134 | 2026-09-13 | brak/nieustalona | dokumentacja | referencja | 2 | Katalog nowych projektów TypeScript |
| ODYN-AI | fork | Python | 2138980 | 2026-10-08 | MIT | agenci | referencja | 2 | Agent uczący się użytkownika; zweryfikować dojrzałość |
| OMEGA-ARGON-FOUNDATION | własne prywatne | Python | 353 | 2026-11-24 | brak/nieustalona | inne | referencja | 2 | Fundament Omega prywatny, niejasny wkład |
| Omega-CNN | własne | Python | 36 | 2026-11-18 | brak/nieustalona | wizja | referencja | 2 | Mały model CNN do wizji |
| Omega-XXX-Absolute | własne prywatne | Python | 42545 | 2026-11-26 | brak/nieustalona | inne | referencja | 2 | Ogromne prywatne repo, tylko selektywny audyt |
| Ontologia-Liczby- | własne | Python | 3522 | 2026-11-10 | brak/nieustalona | pamięć | referencja | 2 | Ontologia i graf wiedzy do pamięci |
| open-agent-builder | fork | — | 1104 | 2025-10-20 | brak/nieustalona | agenci | własny zamiennik | 2 | Wizualny builder agentów; brak licencji |
| open-agent-platform | fork | — | 14136 | 2026-02-25 | MIT | agenci | referencja | 2 | Platforma budowy agentów no-code; wzór UI |
| openai-chatkit-advanced-samples | fork | — | 65842 | 2026-08-01 | NOASSERTION | czat | własny zamiennik | 2 | Przykłady ChatKit; licencja nieustalona |
| openai-chatkit-starter-app | fork | — | 862 | 2026-03-27 | MIT | czat | referencja | 2 | Starter ChatKit z Agent Builder; wzór UI |
| OpenMontage | fork | — | 76452 | 2026-09-06 | AGPL-3.0 | wizja | własny zamiennik | 2 | Agentowa produkcja wideo; AGPL i poza rdzeniem |
| Panstwo-w-Panstwie- | własne | Python | 8241 | 2026-11-11 | brak/nieustalona | inne | referencja | 2 | Duża symulacja Python, słaby związek |
| Paula | fork | — | 3 | 2026-01-01 | brak/nieustalona | czat | własny zamiennik | 2 | Nowy czat AI bez licencji; tylko koncepcja |
| PaulaAI | fork | Python | 126 | 2026-12-28 | Apache-2.0 | czat | referencja | 2 | Projekt AI bez opisu; zweryfikować zakres |
| PLANY-I-POST-PY--W-REPOZYTORIACH | własne | — | 540 | 2026-09-12 | brak/nieustalona | dokumentacja | referencja | 2 | Plany i postępy repozytoriów, kontekst projektów |
| plugin | fork | — | 526 | 2026-08-29 | brak/nieustalona | agenci | własny zamiennik | 2 | Wtyczka agentów kodujących; brak licencji i opisu |
| project-voice | fork | — | 7019 | 2026-07-01 | Apache-2.0 | głos | referencja | 2 | Projekt głosowy bez opisu; zweryfikować zakres |
| Projekt-AI-Safety- | własne | — | 5 | 2026-10-16 | MIT | narzędzia | referencja | 2 | Mały szkic bezpieczeństwa AI, MIT |
| Ptero | fork | — | 641 | 2026-09-10 | Apache-2.0 | czat | referencja | 2 | Czat AI z modelami chmurowymi; ograniczona trafność |
| public-apis | fork | — | 8509 | 2026-09-12 | MIT | dokumentacja | referencja | 2 | Lista darmowych API; źródło pomysłów narzędzi |
| pytorch | fork | — | 1644242 | 2026-10-10 | NOASSERTION | nauka | referencja | 2 | Framework ML; licencja nieustalona, tylko referencja |
| R2-Reasoner | fork | — | 1294 | 2026-01-24 | MIT | nauka | referencja | 2 | Routing modeli LLM badawczy; koncepcja wyboru modelu |
| Rap-Agent | własne | Python | 106 | 2026-10-19 | brak/nieustalona | agenci | referencja | 2 | Agent muzyczny, wzorzec kreacji |
| Resolver-Stable-Diffusion-Client-for-android | fork | — | 13066 | 2026-07-25 | GPL-3.0 | wizja | własny zamiennik | 2 | Klient SD Android; GPL, tylko koncepcja UI |
| sanna | fork | — | 1691 | 2026-08-18 | AGPL-3.0 | agenci | własny zamiennik | 2 | Zaufanie i audyt agentów; AGPL, koncepcja bezpieczeństwa |
| science-skills | fork | — | 2076 | 2026-10-23 | Apache-2.0 | agenci | referencja | 2 | Skille agentów naukowych; ograniczona trafność |
| simulate-sdk | fork | — | 96869 | 2026-06-30 | Apache-2.0 | głos | referencja | 2 | Symulacja agentów głosowych; testy, nie rdzeń |
| skills | fork | — | 911 | 2026-09-03 | MIT | głos | referencja | 2 | Skille ElevenLabs; pomocnicze dla integracji głosu |
| spatial_memory_pipeline | fork | — | 87 | 2024-04-22 | Apache-2.0 | pamięć | referencja | 2 | Pipeline pamięci przestrzennej; zweryfikować trafność |
| Stable-Diffusion | fork | — | 98860 | 2026-09-04 | GPL-3.0 | wizja | własny zamiennik | 2 | Pakiet generacji obrazu desktop; GPL, tylko koncepcja |
| Stable-Diffusion-3.5-Web-UI | fork | — | 37 | 2026-03-17 | MIT | wizja | referencja | 2 | Wkład: wizja; licencja permisywna, używać jako referencji |
| stable-diffusion-webui | fork | Python | 36038 | 2026-09-12 | AGPL-3.0 | wizja | własny zamiennik | 2 | Wkład: wizja; licencja restrykcyjna/brak, pisać własny odpowiednik |
| stitch-skills | fork | — | 248 | 2026-08-17 | Apache-2.0 | MCP | referencja | 2 | Skille dla serwera Stitch MCP; wzór formatu |
| superpowers | fork | — | 4425 | 2026-09-04 | MIT | agenci | referencja | 2 | Framework skilli agentowych; materiał metodyczny |
| Synapse | własne | Python | 1034 | 2026-12-25 | NOASSERTION | gry | referencja | 2 | Deterministyczny silnik reguł przydatny agentom |
| system-prompts-and-models-of-ai-tools | fork | — | 1343 | 2026-02-17 | GPL-3.0 | dokumentacja | własny zamiennik | 2 | Prompty narzędzi AI; GPL, nie kopiować treści |
| tauri | fork | Rust | 99067 | 2026-09-12 | Apache-2.0 | narzędzia | referencja | 2 | Framework aplikacji mobilnych; Chat+ jest natywny |
| tensorflow | fork | — | 1398549 | 2026-10-10 | Apache-2.0 | nauka | referencja | 2 | Framework ML; poza rdzeniem llama.cpp |
| The-Zero-Latency-Builder-Sprint | własne | Rust | 82 | 2026-09-18 | brak/nieustalona | narzędzia | referencja | 2 | Builder Rust, słaby związek mobilny |
| Titans-extrsctor | własne | JavaScript | 59 | 2026-10-10 | brak/nieustalona | narzędzia | referencja | 2 | Ekstraktor JS jako narzędzie pobierania danych |
| traceAI | fork | — | 52482 | 2026-08-27 | Apache-2.0 | narzędzia | referencja | 2 | Wkład: narzędzia; licencja permisywna, używać jako referencji |
| TTS-Latency-Benchmark | fork | — | 63 | 2026-08-07 | brak/nieustalona | głos | własny zamiennik | 2 | Benchmark opóźnień TTS; brak licencji, własny test |
| TTS-Voice-Design-Benchmark | fork | — | 18 | 2026-08-04 | brak/nieustalona | głos | własny zamiennik | 2 | Benchmark projektowania głosu; brak licencji |
| TTS-Voice-Direction-Benchmark | fork | — | 18 | 2026-08-04 | brak/nieustalona | głos | własny zamiennik | 2 | Benchmark kierowania głosem; brak licencji |
| TTS-WebUI | fork | — | 37419 | 2026-09-07 | MIT | głos | referencja | 2 | WebUI wielu silników TTS; przegląd opcji głosowych |
| twine | fork | Kotlin | 77227 | 2026-09-12 | GPL-3.0 | narzędzia | własny zamiennik | 2 | Czytnik RSS Kotlin Compose; GPL, wzór UI |
| ui | fork | — | 19059 | 2026-08-25 | MIT | głos | referencja | 2 | Komponenty UI agentów multimodalnych ElevenLabs |
| virtual-girlfriend | fork | — | 10049 | 2025-04-01 | MIT | głos | referencja | 2 | Interaktywny towarzysz 3D z głosem; ograniczona trafność |
| visual-memory | fork | — | 48 | 2024-09-24 | Apache-2.0 | wizja | referencja | 2 | Badania pamięci wizualnej; materiał naukowy |
| WAO-AI | własne | Python | 21 | 2026-09-12 | brak/nieustalona | agenci | referencja | 2 | Mały system AI Python |
| WAO-AI-2 | własne | JavaScript | 31 | 2026-09-08 | MIT | agenci | referencja | 2 | Mały system AI JavaScript, MIT |
| wda-photo-agent | własne | TypeScript | 38 | 2026-10-04 | brak/nieustalona | wizja | referencja | 2 | Agent fotograficzny TypeScript, wzorce wizji |
| whatsapp-mcp | fork | — | 2989 | 2025-07-13 | MIT | MCP | referencja | 2 | Serwer MCP WhatsApp; wzór integracji komunikatora |
| -TgBotSaleVirtualsNumbers- | fork | Python | 13 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| 26CP3600177-ai-email-generator | fork | — | 4 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| 3d-shapes | fork | Jupyter Notebook | 584 | 2026-11-29 | Apache-2.0 | nauka | odrzucić | 1 | Dataset kształtów 3D, brak związku |
| adobe-design-website | fork | JavaScript | 728 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Strona Adobe Design AEM, brak związku |
| AdultCam-Omega- | własne | Python | 574 | 2026-12-18 | brak/nieustalona | wizja | odrzucić | 1 | Kamera adult poza zakresem produktu |
| Aetheris-DeepTech | własne | — | 1 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Puste repo bez opisu |
| AETHERIS-VAE | własne | — | 1 | 2026-11-29 | brak/nieustalona | wizja | odrzucić | 1 | Puste repo VAE bez kodu |
| Agent-Voice-XXX-Roleplay-18- | własne | — | 12 | 2026-11-29 | brak/nieustalona | głos | odrzucić | 1 | Adult roleplay głosowy poza zakresem |
| agnes-ai-video-suite | fork | HTML | 821 | 2026-11-29 | brak/nieustalona | wizja | odrzucić | 1 | Wizja bez jasnej licencji, poboczna |
| Agriculture_KnowledgeGraph | fork | Python | 342749 | 2026-11-29 | GPL-3.0 | pamięć | odrzucić | 1 | Graf wiedzy rolniczej GPL, domena obca |
| agy-claude-plugin | fork | Shell | 9 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| AhMyth-Android-RAT | fork | Smali | 60260 | 2026-11-29 | GPL-3.0 | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| ai | fork | C++ | 745 | 2026-11-29 | MIT | wizja | odrzucić | 1 | Generator NSFW/wideo, poza zakresem Chat+ |
| AI-Email-Generator | fork | CSS | 20 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| ai-email-generator-2 | fork | JavaScript | 211 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| ai-email-writer | fork | Python | 142 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| AI-Game-Dev-CLI-Core | fork | TypeScript | 404 | 2026-11-29 | MIT | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| ai-novel-generator | fork | Python | 633 | 2026-11-29 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| AI-Powered-Cold-Email-Generator-Job-Client-Outreach | fork | Python | 146 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| AI-Resume-Optimizer | fork | Python | 107353 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| AI_Offensive_MCP_Using_KaliLinux | fork | Python | 886 | 2026-11-29 | MIT | MCP | odrzucić | 1 | MCP ofensywny Kali, poza zakresem i ryzykowne |
| aio-lib-photoshop-api | fork | JavaScript | 8503 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| AIVideoEngineFactory | fork | Python | 32762 | 2026-11-29 | brak/nieustalona | wizja | odrzucić | 1 | Wizja bez jasnej licencji, poboczna |
| Alibaba-Grants | własne | Python | 130 | 2026-11-29 | brak/nieustalona | granty | odrzucić | 1 | Granty poza zakresem Chat+ |
| AllHackingTools | fork | Shell | 14897 | 2026-11-29 | GPL-3.0 | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| alphagenome | fork | Python | 18049 | 2026-11-29 | Apache-2.0 | nauka | odrzucić | 1 | Model genomiki DeepMind, brak związku |
| alphageometry | fork | Python | 47 | 2026-11-29 | Apache-2.0 | nauka | odrzucić | 1 | Geometria symboliczna, brak związku |
| alphageometry2 | fork | Python | 46 | 2026-11-29 | Apache-2.0 | nauka | odrzucić | 1 | Geometria symboliczna, brak związku |
| AltServer-Linux | fork | C | 67 | 2026-11-29 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| androrat | fork | Java | 3152 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| Anthropic-Grants | własne | Python | 36 | 2026-11-29 | MIT | granty | odrzucić | 1 | Granty poza zakresem Chat+ |
| appsmith | fork | TypeScript | 530691 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| AQuA | fork | — | 31026 | 2026-11-29 | NOASSERTION | nauka | odrzucić | 1 | Dataset zadań algebraicznych, brak związku |
| ArchGen | fork | TypeScript | 5039 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Argon-AV | własne prywatne | — | 1 | 2026-11-29 | brak/nieustalona | wizja | odrzucić | 1 | Puste repo audio-wideo |
| astro | fork | Astro | 6475 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| ATF | fork | C# | 143977 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| atrilabs-engine | fork | JavaScript | 33912 | 2026-11-29 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| augmentations_medical_images | fork | Jupyter Notebook | 23 | 2026-11-29 | Apache-2.0 | wizja | odrzucić | 1 | Augmentacje obrazów medycznych, brak związku |
| Aura-Date | własne | Python | 54 | 2026-11-29 | brak/nieustalona | inne | odrzucić | 1 | Aplikacja randkowa poza zakresem |
| Aura-game | własne | C# | 12 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Mała gra C# bez związku |
| AutoFlow-Prompter | fork | — | 1366 | 2026-11-29 | NOASSERTION | wizja | odrzucić | 1 | Wizja bez jasnej licencji, poboczna |
| autopentest-ai | fork | Python | 10180 | 2026-11-29 | Apache-2.0 | MCP | odrzucić | 1 | MCP pentesterski, poza zakresem Chat+ |
| AWD-Predator-Framework | fork | Python | 93 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| Awesome-AI-Hacking-Agents | fork | — | 77 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| awesome-formal-verification | fork | — | 1973 | 2026-11-29 | CC0-1.0 | dokumentacja | odrzucić | 1 | Lista weryfikacji formalnej, brak związku |
| Awesome-Hacking | fork | — | 1472 | 2026-11-29 | CC0-1.0 | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| awesome-jepa | fork | JavaScript | 130 | 2026-11-29 | NOASSERTION | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| Awesome-LLMs-meet-Multimodal-Generation | fork | HTML | 13330 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| awesome-opus5-5-videos | fork | — | 828 | 2026-11-29 | MIT | dokumentacja | odrzucić | 1 | Kolekcja wideo promocyjnych, brak związku |
| Awesome-Quantum-Computing-Platform | fork | — | 387 | 2026-11-29 | MIT | dokumentacja | odrzucić | 1 | Lista platform kwantowych, brak związku |
| awesome-seedance-prompts | fork | TypeScript | 128893 | 2026-11-29 | CC-BY-4.0 | dokumentacja | odrzucić | 1 | Prompty generacji wideo, poboczne |
| awesome-selfhosted | fork | — | 17277 | 2026-11-29 | NOASSERTION | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| Awesome-Serverless-Visual-Workflow-Orchestration | fork | — | 24 | 2026-11-29 | MIT | dokumentacja | odrzucić | 1 | Lista orkiestracji serverless, brak związku |
| base44-platform-starter | fork | JavaScript | 481 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| batteries | fork | Lean | 3890 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Beautiful-Mind | własne prywatne | — | 1 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Puste prywatne repo bez opisu |
| BlackOps-Armarda | fork | C | 60 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| brave | fork | Python | 84 | 2026-11-29 | Apache-2.0 | nauka | odrzucić | 1 | Badawcze uczenie wideo JAX, brak związku |
| brave-browser | fork | — | 20463 | 2026-11-29 | MPL-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Bug-Bounty-Agents | fork | Shell | 251 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| Build-Low-Code-No-Code-Machine-Learning-Web-App. | fork | Python | 177 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Low-code ML web, brak związku mobilnego |
| builder | fork | TypeScript | 317893 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| builder-www | fork | Vue | 17722 | 2026-11-29 | AGPL-3.0 | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| bulk-email-scraper | fork | — | 4 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| CamRaptor | fork | Python | 119 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| CasinoBot | własne | Python | 120 | 2026-11-29 | brak/nieustalona | agenci | odrzucić | 1 | Bot kasynowy poza zakresem produktu |
| CCR-WORLD | własne | — | 426 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Gra AAA bez komponentów czatu |
| Cerestia-AI | własne | — | 1 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Puste repo bez opisu |
| Chemia-game | własne | Kotlin | 232 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Gra edukacyjna Kotlin bez wkładu czatu |
| Cieszyn-Fight | własne | — | 1 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Puste repo gry |
| citibank-van | fork | JavaScript | 323 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Claude-Code-Game-Studios | fork | Shell | 1641 | 2026-11-29 | MIT | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| client-sdk-swift | fork | Swift | 5169 | 2026-11-29 | Apache-2.0 | głos | odrzucić | 1 | LiveKit Swift iOS, poza Androidem |
| CN_Patch.RenPy_Games | fork | — | 145 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| ComfyUI-audio | fork | Python | 90 | 2026-11-29 | GPL-3.0 | głos | odrzucić | 1 | Audio/VoIP bez licencji, słaby związek |
| ComfyUI-LTXVideo | fork | Python | 13115 | 2026-11-29 | NOASSERTION | wizja | odrzucić | 1 | Wizja bez jasnej licencji, poboczna |
| construct-3-games | fork | JavaScript | 83589 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| Context-Engine | fork | C++ | 12937 | 2026-11-29 | NOASSERTION | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| coruna | fork | JavaScript | 7816 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| create-railway | fork | TypeScript | 57 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| cs3-phisher-modded | fork | Kotlin | 6525 | 2026-11-29 | AGPL-3.0 | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| CubicByteWebsite | fork | HTML | 3636 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| CyberStrike | fork | TypeScript | 187346 | 2026-11-29 | AGPL-3.0 | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| Cz-owiek-Roku | własne | Python | 7287 | 2026-12-27 | brak/nieustalona | gry | odrzucić | 1 | Gra AAA bez wkładu do czatu |
| Cz-owiek-Roku-Film | własne | — | 85 | 2026-11-29 | brak/nieustalona | inne | odrzucić | 1 | Projekt filmowy bez związku |
| CzatBotSingularity | własne | — | 1 | 2026-11-29 | brak/nieustalona | czat | odrzucić | 1 | Puste repo czatbota bez kodu |
| datadog-agent | fork | Go | 602567 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Agent monitoringu Datadog, nie agent AI |
| dcache | fork | Java | 342410 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Decepticon | fork | Python | 56789 | 2026-11-29 | Apache-2.0 | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| Desktop-AAA-Game-Builder-No-Code | własne | — | 46 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Desktopowy builder gier poza zakresem |
| Desktop-AAA-Game-Builder-No-Code- | własne | — | 2 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Pusty duplikat buildera gier |
| desktop-tutorial | własne | — | 2 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Tutorial GitHub Desktop bez wkładu |
| Detroit-Become-Human-Randomizer | fork | Python | 512 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| developerPortfolio | fork | JavaScript | 12989 | 2026-11-29 | MIT | dokumentacja | odrzucić | 1 | Szablon portfolio, brak związku |
| dialogic | fork | GDScript | 29453 | 2026-11-29 | MIT | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| dm_control | fork | Python | 99475 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| docs | fork | MDX | 351089 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Dokumentacja nieokreślona, brak licencji i opisu |
| docs2 | fork | TypeScript | 46886 | 2026-11-29 | MIT | dokumentacja | odrzucić | 1 | Dokumentacja Railway, brak związku |
| Dopefolio | fork | HTML | 2219 | 2026-11-29 | GPL-3.0 | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| DorkAgent | fork | Python | 719 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| duix-doc | fork | MDX | 1000 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| EchoPBX | fork | C# | 2213 | 2026-11-29 | GPL-2.0 | głos | odrzucić | 1 | Audio/VoIP bez licencji, słaby związek |
| eclipsa-studio | fork | Dart | 3965 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| electron-builder | fork | TypeScript | 150675 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Pakowanie Electron, poza Androidem |
| elevenlabs-swift-sdk | fork | Swift | 654 | 2026-11-29 | MIT | głos | odrzucić | 1 | SDK Swift iOS, poza Androidem |
| Email-Generation | fork | Python | 10 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| email-generator | fork | JavaScript | 423 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| emailnator-tempmail | fork | JavaScript | 18 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| emotions_courtship | fork | Jupyter Notebook | 19669 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| End-to-End-Kubernetes-Three-Tier-DevSecOps-Project | fork | JavaScript | 1291 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| eSim | fork | Python | 461820 | 2026-11-29 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| eSim-Cloud | fork | JavaScript | 52509 | 2026-11-29 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| esim-response-selection | fork | Python | 1620 | 2026-11-29 | Apache-2.0 | nauka | odrzucić | 1 | Model wyboru odpowiedzi badawczy, przestarzały |
| eSIM-Tools | fork | JavaScript | 25626 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| ESIM2 | fork | Python | 62295 | 2026-11-29 | Apache-2.0 | nauka | odrzucić | 1 | Model NLI badawczy, brak związku |
| expo | fork | TypeScript | 3275679 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | React Native Expo, inny stos niż Compose |
| f95-gallery-gleaner | fork | HTML | 1205 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| FastRecvSMS | fork | Python | 97 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| fdroiddata | fork | Python | 313269 | 2026-11-29 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| fdroidserver | fork | Python | 38381 | 2026-11-29 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Fellowship-Grants | własne | Python | 87 | 2026-11-29 | NOASSERTION | granty | odrzucić | 1 | Granty poza zakresem Chat+ |
| Feng-Grants | własne | — | 1 | 2026-11-29 | brak/nieustalona | granty | odrzucić | 1 | Puste repo grantowe |
| fingerprint-browser-guide.github.io | fork | HTML | 5977 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| flutter | fork | Dart | 383518 | 2026-11-29 | BSD-3-Clause | narzędzia | odrzucić | 1 | Flutter BSD, stos inny niż Kotlin/Compose |
| flutter-instagram-offline-first-clone | fork | Dart | 379255 | 2026-11-29 | NOASSERTION | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| fotografaandrzej333.github.io | własne | — | 1 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Pusta strona GitHub Pages |
| free-esim | fork | — | 14 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| freefield | fork | Python | 147345 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| freemail | fork | JavaScript | 48044 | 2026-11-29 | Apache-2.0 | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| GDevelop | fork | JavaScript | 1717607 | 2026-11-29 | NOASSERTION | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| geeflow | fork | Python | 367 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Datasety geoprzestrzenne Earth Engine, brak związku |
| getbelmo | fork | TypeScript | 109 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| GhidraMCP | fork | Java | 167 | 2026-11-29 | Apache-2.0 | MCP | odrzucić | 1 | MCP reverse engineeringu, poza zakresem |
| Ghost | fork | Python | 450 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| git-lfs | fork | Go | 20547 | 2026-11-29 | NOASSERTION | narzędzia | odrzucić | 1 | Git LFS poza aplikacją, licencja niejasna w API |
| git-patch-viewer | fork | JavaScript | 308 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| github | fork | Rich Text Format | 25884 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| godot-orchestrator | fork | C++ | 9074 | 2026-11-29 | Apache-2.0 | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| gogle-ai-studio | fork | TypeScript | 165 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| gonnect | fork | C++ | 16750 | 2026-11-29 | NOASSERTION | głos | odrzucić | 1 | Audio/VoIP bez licencji, słaby związek |
| google-cloud-node | fork | TypeScript | 1615257 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| GoogleCloudArchitectLabs | fork | Jupyter Notebook | 15222 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| GoogleFlow-Tutorial | fork | HTML | 88 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| grapesjs | fork | TypeScript | 68905 | 2026-11-29 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Gry-planszowe- | własne | JavaScript | 68 | 2026-12-23 | brak/nieustalona | gry | odrzucić | 1 | Gry planszowe poza zakresem Chat+ |
| gsm-sip-bridge | fork | Rust | 4881 | 2026-11-29 | GPL-3.0 | głos | odrzucić | 1 | Audio/VoIP bez licencji, słaby związek |
| hack-skills | fork | CSS | 2226 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| hackai-2025 | fork | Jupyter Notebook | 65060 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| hackbot | fork | Python | 1069 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| hackerai | fork | TypeScript | 15542 | 2026-11-29 | NOASSERTION | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| hackGPT | fork | Jupyter Notebook | 63181 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| hackingtool | fork | Python | 6359 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| Hands-on-with-SMS-MAN-complete-virtual-number-benchmark2026 | fork | — | 8 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| HappyMods | fork | C# | 75 | 2026-11-29 | MIT | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| Heavy-Rain | fork | — | 189 | 2026-11-29 | MIT | gry | odrzucić | 1 | Gra lub silnik gier, brak związku z Chat+ |
| hexstrike-ai | fork | Python | 2177 | 2026-11-29 | MIT | MCP | odrzucić | 1 | MCP narzędzi ofensywnych, poza zakresem |
| High-Delivery-Non-VoIP-Numbers-for-Telegram-WhatsApp-Google-OTP | fork | — | 11 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| hmdm-android | fork | Java | 4249 | 2026-11-29 | Apache-2.0 | narzędzia | odrzucić | 1 | MDM Android, zarządzanie urządzeniami poza zakresem |
| hmdm-docker | fork | Shell | 42 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Obraz Docker MDM, brak związku |
| homebrew-engram | fork | Ruby | 15 | 2026-11-29 | NOASSERTION | pamięć | odrzucić | 1 | Tap Homebrew Engram, sam instalator macOS |
| homebrew-tap | fork | Ruby | 5 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Host-a-Static-Website-on-Amazon-S3 | fork | HTML | 4766 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Materiał poglądowy bez licencji, brak związku |
| Hound-Grants | własne | Python | 115 | 2026-11-29 | MIT | granty | odrzucić | 1 | Granty poza zakresem Chat+ |
| Hub-Sorvegin | własne | — | 1 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Puste repo bez opisu |
| HunyuanPortraitLCM | fork | Python | 1003 | 2026-11-29 | NOASSERTION | wizja | własny zamiennik | 1 | Animacja portretów badawcza, licencja niejasna |
| HunyuanVideo-I2V | fork | Python | 153054 | 2026-11-29 | NOASSERTION | wizja | własny zamiennik | 1 | Image-to-video ciężkie, licencja niejasna |
| IBMVPS | fork | Batchfile | 25275 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| ID-Xbox-Grants | własne | — | 35 | 2026-11-29 | brak/nieustalona | granty | odrzucić | 1 | Granty Xbox poza zakresem |
| ida-pro-mcp | fork | Python | 2299 | 2026-11-29 | MIT | MCP | odrzucić | 1 | MCP IDA Pro, reverse engineering poza zakresem |
| image_obfuscation_benchmark | fork | Python | 2291 | 2026-11-29 | Apache-2.0 | wizja | odrzucić | 1 | Benchmark obfuskacji obrazów, brak związku |
| iris-lean | fork | Lean | 2543 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Issabel-PBX | fork | Python | 243 | 2026-11-29 | GPL-3.0 | narzędzia | odrzucić | 1 | Generator e-mail/numerów OTP, brak związku |
| jeo | fork | Python | 729 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| JieMa_2025 | fork | — | 14 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Kartografia | własne | JavaScript | 20 | 2026-11-29 | brak/nieustalona | inne | odrzucić | 1 | Mała kartografia JS bez związku |
| Keras-GAN | fork | Python | 90526 | 2026-11-29 | MIT | wizja | odrzucić | 1 | Implementacje GAN edukacyjne, przestarzałe |
| Kindroid-discord | fork | TypeScript | 16 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| kinetics-i3d | fork | Python | 406547 | 2026-11-29 | Apache-2.0 | wizja | odrzucić | 1 | Klasyfikacja wideo Kinetics, ciężka badawcza |
| krypton-byte | fork | JavaScript | 6517 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| krypton-byte.github.io | fork | JavaScript | 158 | 2026-11-29 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| L3MON | fork | Smali | 29971 | 2026-11-29 | MIT | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| L3MON-1 | fork | Smali | 21646 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Lemon-termux | fork | Smali | 37871 | 2026-11-29 | brak/nieustalona | narzędzia | odrzucić | 1 | Narzędzie ofensywne/hacking, poza zakresem Chat+ |
| LinuxServerCodes | fork | C++ | 35 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, agentami ani głosem |
| Longview-Philanthropy-Grant | własne | Python | 101 | 2026-11-29 | brak/nieustalona | granty | odrzucić | 1 | Wniosek grantowy poza zakresem |
| lonlybot | fork | TypeScript | 13113 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| lore | fork | Rust | 4072 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Low-Code-No-Code-Platforms | fork | — | 1801 | 2026-11-29 | MIT | dokumentacja | odrzucić | 1 | Lista platform low-code; brak związku z Chat+ |
| LTX-Video | fork | Python | 121 | 2026-11-29 | Apache-2.0 | wizja | odrzucić | 1 | Model generacji wideo; poza rdzeniem Chat+ |
| LTX-Video-Trainer | fork | Python | 157 | 2026-11-29 | Apache-2.0 | wizja | odrzucić | 1 | Trainer modelu wideo; poza rdzeniem Chat+ |
| lume | fork | TypeScript | 74411 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| MadelineProto | fork | PHP | 66503 | 2026-11-29 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| magento2-page-builder | fork | JavaScript | 55335 | 2026-11-29 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| mailtm-client | fork | Python | 13 | 2026-11-29 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| mailtm_client | fork | Dart | 192 | 2026-11-29 | BSD-3-Clause | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| malware-1 | fork | C++ | 586473 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Man-in-the-year | własne | — | 18 | 2026-11-29 | brak/nieustalona | gry | odrzucić | 1 | Szkic gry AAA bez wkładu |
| mars | fork | Python | 36829 | 2026-11-29 | Apache-2.0 | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| MCP-Android- | własne | — | 1 | 2026-11-29 | brak/nieustalona | MCP | odrzucić | 1 | Puste repo mimo trafnej nazwy MCP |
| mojealterego.github.io | własne | JavaScript | 3574 | 2026-11-29 | brak/nieustalona | dokumentacja | odrzucić | 1 | Strona WWW bez komponentów czatu |
| My-project-2 | fork | Wolfram Language | 102 | 2026-11-29 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| narrativeqa | fork | — | 4995 | 2020-04-15 | Apache-2.0 | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Nas-Manager-App | fork | — | 2346 | 2026-11-10 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| NavierStokesAndEuler | fork | — | 8370 | 2026-09-10 | Apache-2.0 | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| NekokoLPA | fork | — | 18478 | 2026-08-18 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Neo-residency-Grants | własne | Python | 73 | 2026-09-05 | MIT | granty | odrzucić | 1 | Granty poza zakresem Chat+ |
| NeoApps.AI-CodeGenerator | fork | — | 5318 | 2025-01-08 | BSD-3-Clause | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| NetGuard | fork | — | 28829 | 2026-08-01 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| NeuroAdapt-AI | własne | — | 5 | 2026-10-16 | NOASSERTION | inne | odrzucić | 1 | Szkic 5KB bez implementacji |
| no-code-ml-mpodel-training-app | fork | — | 67 | 2024-03-24 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| No-code_AI_app_builder | fork | — | 15295 | 2025-12-22 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| nocobase | fork | — | 356370 | 2026-09-11 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| nocodb | fork | TypeScript | 644639 | 2026-09-12 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| nsfw_data_scraper | fork | — | 8472 | 2024-01-21 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| octelium | fork | — | 37178 | 2026-10-05 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OmegaBrowsers | własne | — | 0 | 2026-11-21 | brak/nieustalona | narzędzia | odrzucić | 1 | Puste repo przeglądarkowe |
| Omni-mobile | własne | Kotlin | 4 | 2026-09-08 | brak/nieustalona | czat | odrzucić | 1 | Szkic mobilny Kotlin 4KB |
| OmniCore-Revolution-System-17. | fork | Java | 441160 | 2026-12-02 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OmniCore-Revolution-System-7.0.0_r1 | fork | C | 6523776 | 2026-12-07 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OmniCore-Revolution-System-8.1 | fork | Java | 312936 | 2026-12-02 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OmniVideo-100K | fork | — | 4696 | 2026-07-08 | Apache-2.0 | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OmniVideoBench | fork | — | 287001 | 2026-02-12 | brak/nieustalona | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OnePort | fork | — | 203 | 2026-11-12 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OnlineSimBot | fork | — | 31 | 2026-01-08 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OnlineSimBot2 | fork | — | 21 | 2026-08-02 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Open-Generative-AI | fork | — | 114561 | 2026-09-11 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| open5gs | fork | — | 86734 | 2026-09-14 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| open5gs_5gc_ueransim_sample_config | fork | — | 660 | 2024-05-05 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| open_nsfw_android | fork | — | 193636 | 2023-04-08 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| open_spiel | fork | — | 41414 | 2026-10-25 | Apache-2.0 | gry | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OpenAI-Api-Unreal | fork | — | 55 | 2021-09-05 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OpenAlpha_Evolve | fork | — | 241 | 2025-05-31 | MIT | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| openchakra | fork | — | 3825 | 2024-06-06 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OpenCodeEnterpise | fork | Python | 332 | 2026-09-12 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OpenConstructionERP | fork | TypeScript | 1198637 | 2026-09-12 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OpenDevin | fork | — | 22804 | 2026-07-21 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| OpenMusic | fork | — | 2155 | 2025-06-26 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| openpilot | fork | — | 4879687 | 2026-09-19 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| optax | fork | — | 11184 | 2026-10-24 | Apache-2.0 | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pageplug | fork | — | 755897 | 2025-12-01 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pangolin | fork | — | 92902 | 2026-10-07 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Paths-of-Delight | własne | C# | 58 | 2026-10-04 | brak/nieustalona | gry | odrzucić | 1 | Gra C# bez wkładu czatu |
| PaulaA | fork | — | 4 | 2026-01-01 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pegasus-one | fork | — | 17 | 2022-07-22 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Pegasus-samples | fork | — | 8239 | 2021-07-27 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pegasus-skills | fork | — | 30 | 2026-08-04 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pegasus_spyware | fork | Smali | 3748 | 2026-09-12 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pennywiseai-tracker | fork | — | 64021 | 2026-10-08 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pentagram | fork | — | 3112 | 2026-08-15 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| perplexicapp | fork | — | 1763 | 2026-02-18 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| phasecoder | fork | — | 31430 | 2026-08-05 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| phisher98 | fork | — | 14 | 2026-01-22 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| photocraft | fork | — | 84134 | 2026-10-25 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| physics-IQ-benchmark | fork | — | 68217 | 2026-10-20 | NOASSERTION | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Pixel-turn-on-5G-Volte-and-automatically-register-with-IMS | fork | — | 95 | 2025-10-28 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| PixelVision8 | fork | — | 11947 | 2023-01-04 | MS-PL | gry | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pjproject-archive | fork | — | 42491 | 2021-09-14 | GPL-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| plasmic | fork | — | 323425 | 2026-09-11 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| platform_manifest | fork | — | 222535 | 2025-11-19 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| PornHub | fork | — | 81 | 2025-12-10 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| PornHub.bundle | fork | — | 2093 | 2024-03-02 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| PornHubBot | fork | — | 2968 | 2017-04-10 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Prawda-czy-wyzwanie | własne | Kotlin | 83 | 2026-10-05 | brak/nieustalona | gry | odrzucić | 1 | Gra towarzyska Kotlin poza zakresem |
| predator | fork | — | 23545 | 2026-01-02 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| prim-ftpd | fork | — | 17943 | 2026-08-13 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Private-couples-experience | własne | HTML | 10 | 2026-09-08 | brak/nieustalona | inne | odrzucić | 1 | Strona HTML dla par poza zakresem |
| Projekt-AGI | własne | Python | 8 | 2026-10-16 | brak/nieustalona | agenci | odrzucić | 1 | Szkic AGI bez implementacji |
| Projekt-AI-Edge | własne | — | 0 | 2026-10-16 | brak/nieustalona | inferencja GGUF | odrzucić | 1 | Puste repo edge AI |
| Projekt-Anthropic-Fellows | własne | — | 0 | 2026-10-16 | brak/nieustalona | granty | odrzucić | 1 | Puste repo fellowship grantowego |
| Projekt-Anysphere- | własne | — | 6 | 2026-10-16 | brak/nieustalona | dokumentacja | odrzucić | 1 | Mały szkic projektu bez kodu |
| Projekt-Crew-AI | własne | — | 1 | 2026-10-16 | brak/nieustalona | agenci | odrzucić | 1 | Puste repo CrewAI bez kodu |
| Projekt-HOUND-Heuristic-Observation-of-Unaligned-Networked-Decisions- | własne | — | 0 | 2026-10-16 | brak/nieustalona | agenci | odrzucić | 1 | Puste repo HOUND bez kodu |
| Projekt-LuminaCore | własne | — | 4 | 2026-10-16 | brak/nieustalona | inne | odrzucić | 1 | Szkic 4KB bez implementacji |
| Projekt-Mem0 | własne | — | 0 | 2026-10-16 | brak/nieustalona | pamięć | odrzucić | 1 | Puste repo pamięci Mem0 |
| Projekt-NeuroMaintenance-4.0 | własne | — | 0 | 2026-10-09 | brak/nieustalona | inne | odrzucić | 1 | Puste repo bez opisu |
| Projekt-NeuroSteer- | własne | — | 5 | 2026-10-16 | brak/nieustalona | inne | odrzucić | 1 | Szkic 5KB bez implementacji |
| Projekt-Phidata- | własne | — | 0 | 2026-10-16 | brak/nieustalona | agenci | odrzucić | 1 | Puste repo Phidata bez kodu |
| Projekt-UIDO-AI | własne | — | 0 | 2026-10-16 | brak/nieustalona | brak związku | odrzucić | 1 | Puste repo bez opisu |
| Projekt-VC-Decart-AI- | własne | — | 0 | 2026-10-16 | brak/nieustalona | wizja | odrzucić | 1 | Puste repo wizji Decart |
| prompt-challenger-personal-ia | fork | — | 1086 | 2024-08-09 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pwa-studio | fork | — | 527362 | 2026-10-23 | OSL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| pycolab | fork | — | 448 | 2019-09-06 | Apache-2.0 | gry | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| PyPhone | fork | — | 354 | 2020-12-20 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Qwen2.5-Sex | fork | — | 53 | 2024-10-06 | Apache-2.0 | inne | odrzucić | 1 | Fine-tune modelu o tematyce wrażliwej; poza zakresem |
| railpack | fork | — | 26167 | 2026-09-12 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| railway-design | fork | — | 6982 | 2026-08-03 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| railway-go-sdk | fork | — | 21 | 2026-08-25 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| railway-skills | fork | — | 646 | 2026-09-05 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| ran | fork | — | 7015 | 2026-02-14 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| rat-collection | fork | — | 67893 | 2022-04-27 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| react-native-windows | fork | — | 386295 | 2026-09-11 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| react-portfolio | fork | — | 14867 | 2026-08-03 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Red-Team-LLM- | własne | — | 2 | 2026-10-16 | brak/nieustalona | narzędzia | odrzucić | 1 | Puste repo red-team LLM |
| regress-lm | fork | — | 27382 | 2026-10-22 | Apache-2.0 | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| renpy | fork | Ren'Py | 225202 | 2026-09-12 | brak/nieustalona | gry | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| representations4d | fork | — | 3436 | 2026-10-19 | Apache-2.0 | wizja | odrzucić | 1 | Modele wizji 4D; brak związku praktycznego |
| RNGeesus | fork | — | 1380 | 2023-03-23 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Roblox-Grants | własne | Lua | 91 | 2026-09-08 | brak/nieustalona | granty | odrzucić | 1 | Granty Roblox poza zakresem |
| RSIAI0 | fork | — | 574 | 2025-06-14 | MIT | inne | odrzucić | 1 | Scaffolding ASI; brak praktycznego wkładu do Chat+ |
| saltcorn | fork | — | 334707 | 2026-09-11 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Samsung_Kernels | fork | — | 2447244 | 2026-11-20 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| santamonica | fork | — | 9658 | 2026-02-22 | CC0-1.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| scoop-bucket | fork | — | 2 | 2026-08-26 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SeaShell | fork | — | 19515 | 2024-09-20 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| secret-pie-adult-edition-unlocked | fork | — | 3 | 2025-08-06 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SentimentAnalysisRNN-miniguide | fork | — | 6134 | 2018-07-30 | GPL-3.0 | nauka | odrzucić | 1 | Przewodnik RNN analizy sentymentu; brak wkładu praktycznego |
| SentryPeerHQ | fork | — | 4800 | 2026-06-22 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SexLab | fork | — | 206447 | 2026-08-30 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SExtractor | fork | — | 90777 | 2026-09-20 | GPL-3.0 | gry | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Shadowbroker | fork | — | 13558 | 2026-09-05 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| sherpa | fork | — | 5844 | 2020-10-18 | GPL-3.0 | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| ShipinKit | fork | — | 153 | 2026-07-31 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| sipdroid | fork | — | 5424 | 2026-07-06 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| skills-phone | fork | — | 79 | 2026-08-10 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| skillsOPENai | fork | — | 2528 | 2026-09-08 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SkyTime-IBM-Cloud | własne | — | 0 | 2026-10-16 | brak/nieustalona | narzędzia | odrzucić | 1 | Puste repo chmurowe bez kodu |
| SMS-MAN-Reality-Check-2026-cheap-numbers-hidden-trads | fork | — | 7 | 2026-09-11 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SMS-MAN-Technical-Review-delivery-reliability-and-API-response-tim | fork | — | 5 | 2026-09-11 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SMS-MAN-vs-OnlineSIM-2026-disposable-numbers-from-0.01-service-compariso | fork | — | 4 | 2026-07-21 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SMS-MAN-vs-TextNow-2026-free-vs-paid-virtual-numbers-key | fork | — | 5 | 2026-06-22 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| sms-verification-platforms | fork | — | 9534 | 2026-07-23 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SNK-RAT | fork | — | 11774 | 2026-07-27 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| softphone | fork | — | 5368 | 2026-09-03 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| South-Park-Grants | własne | Python | 64 | 2026-09-05 | NOASSERTION | granty | odrzucić | 1 | Granty poza zakresem Chat+ |
| SpyNote | fork | — | 22061 | 2026-08-13 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SPYZIER-APP | fork | — | 146 | 2025-11-16 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| srsRAN_4G | fork | — | 67944 | 2026-09-14 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| srsRAN_matlab | fork | — | 2112 | 2026-03-27 | BSD-2-Clause | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| story-generator | fork | — | 305 | 2025-06-01 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| stryker-js | fork | — | 138356 | 2026-09-11 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| strykerapp | fork | — | 16946 | 2026-08-13 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| stumblybot | fork | — | 20 | 2017-12-16 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| suno-cli | fork | — | 541 | 2026-07-20 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| superhuman | fork | — | 15740 | 2026-10-20 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| synthidbio | fork | — | 756354 | 2026-10-08 | Apache-2.0 | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| SYSTEM-EKSPERCKI-GRANT-BUSINESS-ARCHITECT | własne | Python | 6 | 2026-09-08 | brak/nieustalona | granty | odrzucić | 1 | System grantowy poza zakresem Chat+ |
| Taluxi-Open-Source | fork | — | 6255 | 2024-06-16 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| TARS | fork | — | 2282 | 2025-01-17 | MIT | agenci | odrzucić | 1 | Automatyzacja pentestów agentami; poza zakresem |
| tart | fork | — | 18653 | 2026-09-30 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| task-models | fork | — | 707 | 2018-07-17 | brak/nieustalona | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| td | fork | — | 69386 | 2026-10-21 | BSL-1.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Telegram | fork | — | 789562 | 2026-10-20 | GPL-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| telegram_googleFlow_bot | fork | — | 18 | 2026-08-25 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| telephony | fork | — | 568 | 2026-06-23 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Temp-SMS-Receive | fork | — | 30 | 2024-06-16 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| tempmail | fork | — | 789 | 2024-05-18 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| TempMailBot | fork | — | 20 | 2026-07-19 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| tempnumber-api-client | fork | — | 50 | 2024-06-15 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Temporal-3D-Pose-Kinetics | fork | — | 19 | 2024-08-30 | Apache-2.0 | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| terraform-aws-mongodb | fork | — | 584 | 2020-05-28 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| terraform-aws-mongodb-ec2 | fork | — | 362 | 2020-11-25 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| terraform-provider-mongodb | fork | — | 103 | 2024-03-17 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Text-To-Video-API | fork | — | 11 | 2026-08-02 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Text2Image-Generation | fork | — | 34133 | 2024-11-03 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| TheFatRat | fork | — | 487954 | 2024-03-17 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| threema-android | fork | — | 114261 | 2026-09-01 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| tiktok-downloader | fork | — | 2776 | 2024-06-27 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| tinyfish-cookbook | fork | — | 43831 | 2026-10-08 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| TinyWebServer | fork | — | 57302 | 2024-07-05 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| tmpsms | fork | — | 551 | 2023-11-18 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| ToolJet | fork | — | 1706064 | 2026-09-11 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| TorBot | fork | — | 14460 | 2026-09-04 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| TrueRandomNumberGenerator | fork | — | 42 | 2024-10-11 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| twilio-pbx | fork | — | 433 | 2024-01-11 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| UERANSIM | fork | — | 5057 | 2026-09-09 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| ULTIMATE-APP | własne | — | 74 | 2026-02-27 | brak/nieustalona | inne | odrzucić | 1 | Aplikacja desktopowa bez związku |
| unity | fork | — | 4107 | 2026-07-07 | MIT | głos | odrzucić | 1 | SDK ElevenAgents Unity; poza zakresem Android |
| Unity-AI-Animation | fork | — | 39928 | 2026-09-28 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-Cinemachine | fork | — | 31132 | 2026-09-28 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-InputSystem | fork | — | 30514 | 2026-09-28 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-Navigation | fork | — | 30662 | 2026-09-28 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-ParticleSystem | fork | — | 40385 | 2026-09-28 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-ProBuilder | fork | — | 37400 | 2026-09-28 | Apache-2.0 | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-Splines | fork | — | 30892 | 2026-09-28 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-Terrain | fork | — | 31021 | 2026-09-28 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-Tilemap | fork | — | 30515 | 2026-09-28 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-Timeline | fork | — | 30970 | 2026-09-28 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-AI-Tools-Template | fork | — | 13772 | 2026-09-27 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-Grants | własne | — | 24 | 2026-09-05 | brak/nieustalona | granty | odrzucić | 1 | Granty Unity poza zakresem |
| unity-mcp | fork | — | 45259 | 2026-09-05 | MIT | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unity-MCP2 | fork | — | 182023 | 2026-10-04 | Apache-2.0 | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unreal-AI-EnhancedInput | fork | — | 89 | 2026-08-14 | Apache-2.0 | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unreal-AI-GAS | fork | — | 88 | 2026-08-14 | Apache-2.0 | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unreal-AI-Landscape | fork | — | 87 | 2026-08-14 | Apache-2.0 | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unreal-AI-Niagara | fork | — | 92 | 2026-08-14 | Apache-2.0 | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unreal-AI-PCG | fork | — | 78 | 2026-08-14 | Apache-2.0 | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unreal-AI-Template | fork | — | 90 | 2026-08-14 | Apache-2.0 | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| Unreal-MCP | fork | — | 4052 | 2026-10-04 | Apache-2.0 | gry | odrzucić | 1 | Narzędzia MCP silnika gier; poza zakresem Chat+ |
| UserLAnd | fork | — | 43099 | 2026-09-04 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Veil | fork | — | 756 | 2023-10-09 | GPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| video_comp | fork | — | 9 | 2025-04-09 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| VideoiOSSDK | fork | — | 23141 | 2025-08-11 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| videoprism | fork | — | 1722 | 2026-10-20 | Apache-2.0 | wizja | odrzucić | 1 | Enkoder wideo badawczy; brak związku praktycznego |
| virtual-phone | fork | — | 25928 | 2013-03-16 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Virtual-SMS-at-scale-evaluating-SMS-MAN-s-2026-infrastructu | fork | — | 7 | 2026-09-11 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| visionclaw | fork | — | 3824 | 2026-03-20 | MIT | wizja | odrzucić | 1 | Asystent Vision Pro; poza zakresem Android |
| VoIP-Spoofing-Research | fork | — | 26 | 2026-07-08 | brak/nieustalona | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| volatility-attributeht | fork | — | 140 | 2015-08-19 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| vscode | fork | — | 1564699 | 2026-10-16 | MIT | narzędzia | odrzucić | 1 | Edytor desktop; brak związku z Chat+ |
| WebServer | fork | — | 57857 | 2023-12-02 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| webstudio | fork | TypeScript | 139729 | 2026-09-12 | AGPL-3.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| wifi-densepose | fork | — | 8142 | 2026-01-14 | MIT | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| Wn-O-PFRON-Innowacyjna-Pracownia-In-ynierii-Odwrotnej-Skanowania-3D- | własne | — | 8 | 2026-10-16 | brak/nieustalona | granty | odrzucić | 1 | Wniosek PFRON i skanowanie 3D |
| work-companion-pro | fork | — | 416 | 2026-05-15 | brak/nieustalona | nauka | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| World-Casino-Game | własne | TypeScript | 1047 | 2026-12-25 | brak/nieustalona | gry | odrzucić | 1 | Gra kasynowa bez związku z czatem |
| xalgorix | fork | Go | 54502 | 2026-09-12 | Apache-2.0 | agenci | odrzucić | 1 | Agenci pentestingowi; poza zakresem i ryzykowne |
| xtempmail | fork | — | 7214 | 2023-07-18 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| youpac-ai | fork | — | 3800 | 2025-06-30 | brak/nieustalona | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| YuE | fork | Python | 28071 | 2026-09-12 | Apache-2.0 | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |
| zenoh | fork | — | 28208 | 2026-10-09 | NOASSERTION | brak związku | odrzucić | 1 | Brak związku z czatem, MCP, pamięcią lub głosem |

## Już w rejestrze komponentów (70) — przeanalizowane wcześniej

1. paulaai2, 2. Omega-Atomic-Chat, 3. OMEGA-MCP-Server, 4. Knowledge-projects, 5. Projekt-ALETHEIA-AI-, 6. ocaf-runtime, 7. Omnitemporal-memory, 8. Ai-game-factory, 9. Server, 10. Matematyka, 11. Art-Mat-Engine-, 12. ai-game-builder, 13. Super-Brain-, 14. Digital-Life, 15. Sms-gateway, 16. Problemy-milenijne, 17. AI-New, 18. New-Math-Engine, 19. Omega-X-Evolution-, 20. OMEGA-Professional-Studio-PS, 21. LoLa-AI, 22. OMEGA-Fusion, 23. Locally-XXX, 24. Genesis, 25. Omega-Chat, 26. chat-ui, 27. High-Deep, 28. GeoDepth, 29. n8n-nodes-useapi, 30. n8n-nodes-futureagi, 31. MyGirlGPT, 32. MumbleLink, 33. multidim-image-augmentation, 34. mujoco_menagerie, 35. mujoco, 36. motion-forecasting, 37. mobile-use, 38. mobile-mcp, 39. MMVC_Trainer, 40. mini-mobile-7, 41. MetaGPT, 42. Meta3D, 43. mersenne-twister-predictor, 44. mdas_mongodb, 45. MCQ-Generator-Using-Langchain-and-OpenAI, 46. mcpo, 47. mcp-server-phone, 48. MCP-Server-Eleven-Labs, 49. mcp-server, 50. material-design-icons, 51. MaxVideoAi, 52. localmind, 53. llama.cpp, 54. LocalAI, 55. llmedge, 56. lean4, 57. langgraph, 58. langchain, 59. langflow, 60. hhvm, 61. hermes-mobile, 62. mcp-coding-agent, 63. mcp, 64. MaxKB, 65. maui, 66. MATS-Grants, 67. mathlib4, 68. mathematics_in_lean, 69. mathematics_dataset, 70. mathematics_conjectures.

Szczegóły, licencje zweryfikowane w plikach i kolejność włączania:
`docs/COMPONENTS.md`. Paczki: `intake/INDEX.md`.
