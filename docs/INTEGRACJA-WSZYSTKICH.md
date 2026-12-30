# Integracja wszystkich repozytoriów — mapa modułów

Decyzja Andrzeja (30.12.2026): oprócz Game Buildera ma być jeszcze
**App Builder**, a integracja obejmuje **wszystkie wymienione
repozytoria**. Ten dokument mapuje każdą z **235 pozycji** rejestru
`docs/COMPONENTS.md` na moduł docelowy, falę wdrożenia, decyzję
licencyjną i status. Dane maszynowe: `docs/integracja-wszystkich.json`.
**Pokrycie zweryfikowane skryptem: 235/235, numeracja 1–235 bez luk.**

## Moduły i fale

| Moduł | Pozycji |
|---|---|
| rdzeń czatu/LLM | 33 |
| Game Builder | 7 |
| App Builder | 13 |
| foto | 14 |
| wideo | 4 |
| głos | 27 |
| MCP | 31 |
| agenci/pamięć | 53 |
| modele/RAG | 26 |
| ikony/dokumentacja | 27 |

Fale wg priorytetu rejestru: fala 1 (prio 5) = 30, fala 2 (prio 4) = 79, fala 3 (prio 3) = 95, fala 4 (prio ≤2) = 31. W obrębie fali kolejność: rdzeń czatu/LLM → MCP → agenci/pamięć → modele/RAG → głos → Game Builder → App Builder → foto → wideo → ikony/dokumentacja.

## Zasady licencyjne (obowiązują każdą pozycję)

- MIT/Apache-2.0/BSD/CC0: włączenie z atrybucją i NOTICE, wersja przypięta.
- GPL/AGPL/LGPL/BSL/CC BY-NC: **nie kopiować** — własny zamiennik zgodny
  z projektem albo narzędzie zewnętrzne za zaporą IPC/MCP (np. GIMP,
  darktable, Shotcut, Kdenlive wg `docs/ANALIZA_RYNKU.md`).
- Brak/nieustalona licencja: weryfikacja pliku LICENSE przed kopiowaniem;
  do tego czasu tylko referencja albo własna wersja. Kod własny Andrzeja
  traktowany jako własny (LICENSE projektu do decyzji).
- Oryginalne repozytoria bez zmian; sekrety nigdy nie kopiowane
  (tylko nazwy plików); koszt 0 zł, bez kont i zakupów.

## rdzeń czatu/LLM (33)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 2 | Omega-Atomic-Chat | 1 | 5 | LICENSE jest, typ **niezweryfikowany**; third-party osobno | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 25 | Omega-Chat | 1 | 5 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 75 | gallery | 1 | 5 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 80 | local-llms-on-android | 1 | 5 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 82 | maskan | 1 | 5 | GPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 86 | ollama | 1 | 5 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 87 | oxproxion | 1 | 5 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 89 | pocketpal-ai | 1 | 5 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 92 | Uncensored-Local-AI-Multiplatform | 1 | 5 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 21 | LoLa-AI | 2 | 4 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 26 | chat-ui | 2 | 4 | Apache-2.0 (Hugging Face) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 103 | AURELIS-AI | 2 | 4 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 117 | enklayve | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 123 | gpt_mobile | 2 | 4 | GPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 126 | layla-sdk | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 127 | Librechat-Mobile | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 135 | omega7-messenger | 2 | 4 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 137 | open-router-android-client | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 144 | SillyTavern | 2 | 4 | AGPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 148 | ToolNeuron | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 150 | unsloth | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 9 | Server | 3 | 3 | brak; opcjonalny `universal-brain` Meta FAIR | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 160 | aihub | 3 | 3 | GPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 168 | awesome-free-llm-apis | 3 | 3 | CC0-1.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 174 | chathub | 3 | 3 | GPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 176 | Cisza | 3 | 3 | AGPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 181 | element-x-android | 3 | 3 | AGPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 184 | firecrawl | 3 | 3 | AGPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 193 | JARVIS-2.0 | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 201 | Nebius-x-NVIDIA-Global-AI-Hackathon | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 215 | OpenLLM | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 222 | simplex-chat | 3 | 3 | AGPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 233 | USB-Uncensored-LLM | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |

## Game Builder (7)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 8 | Ai-game-factory | 2 | 4 | brak; `FLOOT-SOURCE-SNAPSHOT.md` do audytu | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 189 | Gra-dla-par | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 12 | ai-game-builder | 4 | 2 | brak; submoduły = cudze licencje | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 32 | MumbleLink | 4 | 1 | **LGPL-3.0** | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | odrzucone — nie wdrażać |
| 34 | mujoco_menagerie | 4 | 1 | agregat licencji per katalog (MIT/BSD/Apache i in.) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | odrzucone — nie wdrażać |
| 35 | mujoco | 4 | 1 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 42 | Meta3D | 4 | 2 | MIT (Meta3D authors) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |

## App Builder (13)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 73 | Box | 1 | 5 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 22 | OMEGA-Fusion | 2 | 4 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 93 | activepieces | 2 | 4 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 108 | claude-code-android | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 59 | langflow | 3 | 3 | MIT (Langflow) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 164 | artemis | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 177 | compose-multiplatform | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 200 | n8n | 3 | 3 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 207 | OMEGA-X-ANDROID-SECURITY-ABSOLUTE-FRONTIER-2026-2027- | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 221 | sim | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 227 | TaskingAI | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 228 | termux-app | 3 | 3 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 65 | maui | 4 | 1 | MIT (.NET Foundation) + THIRD-PARTY-NOTICES | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |

## foto (14)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 91 | saient | 1 | 5 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 128 | Local-Diffusion | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 129 | local-dream | 2 | 4 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 145 | stable-diffusion.cpp | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 180 | Duix-Mobile | 3 | 3 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 191 | InvokeAI | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 195 | jetpack-camera-app | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 202 | nightmare-mobile | 3 | 3 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 204 | ODYN-Diffusion-Android | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 223 | Stable-Diffusion-KMP | 3 | 3 | AGPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 20 | OMEGA-Professional-Studio-PS | 4 | 1 | dual MIT + Apache-2.0 (PhotoCraft) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 28 | GeoDepth | 4 | 2 | brak; DA3 Apache-2.0 wg NOTICE | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 33 | multidim-image-augmentation | 4 | 1 | Apache-2.0 (google-deepmind) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 44 | mdas_mongodb | 4 | 1 | **brak pliku LICENSE** | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | odrzucone — nie wdrażać |

## wideo (4)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 102 | Android-AI-Studio | 2 | 4 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 155 | Aether-Photo-Video- | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 29 | n8n-nodes-useapi | 4 | 2 | brak pliku; `package.json` MIT (upstream) | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 51 | MaxVideoAi | 4 | 1 | **BSL 1.1** (Adrien Millot) + NOTICE | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | odrzucone — nie wdrażać |

## głos (27)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 55 | llmedge | 1 | 5 | Apache-2.0; submoduły llama/whisper/stable-diffusion.cpp osobno | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 79 | Llamatik | 1 | 5 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 85 | OGAM | 1 | 5 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 54 | LocalAI | 2 | 4 | MIT (Ettore Di Giacinto) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 99 | agents-voice | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 107 | breeze-tts | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 115 | elevenlabs-android | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 136 | OmniVoice | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 138 | OpenVoice | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 143 | sannabotapp | 2 | 4 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 149 | Uncensored-Local-Studio | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 151 | VoxCPM | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 31 | MyGirlGPT | 3 | 3 | **brak** (upstream Synthintel0) | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 39 | MMVC_Trainer | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 161 | alexandria-audiobook | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 170 | bark | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 172 | CALL-E-Your-Code-Is-Calling-Hacktown | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 182 | elevenlabs-python | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 192 | ivr-llm | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 198 | MahaTTS | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 216 | packages | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 219 | RayCodes_Breeze_TTS_2 | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 220 | ride-voice-agent | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 229 | tortoise-tts | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 234 | voice-builder | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 235 | VoxCPM2_portable | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 15 | Sms-gateway | 4 | 2 | brak; usługi zewnętrzne własne licencje | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |

## MCP (31)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 3 | OMEGA-MCP-Server | 1 | 5 | brak (`private: true`) | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 52 | localmind | 1 | 5 | MIT (Abdul Momin Sakib) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 71 | agent | 1 | 5 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 74 | engram | 1 | 5 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 83 | mcp-context-forge | 1 | 5 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 84 | NewGPT | 1 | 5 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 38 | mobile-mcp | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 46 | mcpo | 2 | 4 | MIT (Open WebUI) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 48 | MCP-Server-Eleven-Labs | 2 | 4 | MIT (fotografandrzejmikulski-bit) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 62 | mcp-coding-agent | 2 | 4 | **brak pliku LICENSE** (kod własny) | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 95 | Agent-Android | 2 | 4 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 97 | Agent-God-Level-Omega | 2 | 4 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 105 | awesome-mcp-servers | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 112 | DesktopCommanderMCP | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 116 | elevenlabs-mcp | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 119 | ext-skills | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 121 | firecrawl-mcp-server | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 122 | github-mcp-server | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 132 | mcp-toolbox | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 142 | rust-sdk | 2 | 4 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 63 | mcp | 3 | 3 | Apache-2.0 (IBM) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 175 | chrome-devtools-mcp | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 178 | computer-use-linux | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 183 | example-remote-server | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 187 | gemini-notebook-mcp-cli | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 188 | git-mcp | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 203 | notebooklm-mcp | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 225 | sugar-mcp | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 18 | New-Math-Engine | 4 | 1 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 47 | mcp-server-phone | 4 | 2 | MIT (VirtualSMS) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 49 | mcp-server | 4 | 2 | MIT (SMS SERVICES PTE. LTD.) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |

## agenci/pamięć (53)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 61 | hermes-mobile | 1 | 5 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 76 | graphiti | 1 | 5 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 77 | Kai | 1 | 5 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 88 | PhoneClaw | 1 | 5 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 90 | Rivo-Agent-Application | 1 | 5 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 6 | ocaf-runtime | 2 | 4 | brak pliku; `Cargo.toml` MIT; `vendor/` EPL-2.0 OR Apache-2.0 | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 7 | Omnitemporal-memory | 2 | 4 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 37 | mobile-use | 2 | 4 | Apache-2.0 + NOTICE | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 41 | MetaGPT | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 57 | langgraph | 2 | 4 | MIT (LangChain, Inc.) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 94 | Ageni-AI-mojealterego | 2 | 4 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 96 | agent-framework | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 98 | agenticSeek | 2 | 4 | GPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 100 | agentskills | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 101 | Android-Agent- | 2 | 4 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 104 | autogen | 2 | 4 | CC-BY-4.0 | wg decyzji w rejestrze; zweryfikować w pliku przed kopiowaniem | referencja projektowa |
| 109 | codex | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 110 | Codex-Android | 2 | 4 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 111 | crewAI | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 118 | episodic-memory | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 125 | honcho | 2 | 4 | AGPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 130 | locally-uncensored | 2 | 4 | AGPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 134 | Omega-Studio | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 146 | sugar | 2 | 4 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 147 | THOR-AI | 2 | 4 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 152 | ZeroAI | 2 | 4 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 154 | 500-AI-Agents-Projects | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 156 | AgentGPT | 3 | 3 | GPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 157 | agents | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 158 | Agents-for-Humans-Hackathon | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 159 | aider | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 162 | amplio | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 165 | AutoAgent | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 166 | AutoGPT | 3 | 3 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 167 | awesome-agent-skills | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 171 | book-to-skill | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 173 | ChatDev | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 179 | deep-research-agent | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 185 | Flowise | 3 | 3 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 186 | future-agi | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 190 | ImandraX-DGM- | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 194 | JARVIS-Omega-Infinity | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 196 | kernel-browser-automation-starter | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 197 | llm-graph-builder | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 199 | mobile-ai-agents | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 205 | Omega-Hypercore | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 206 | OMEGA-X | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 209 | OmniMAS-Advanced | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 211 | opencode | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 212 | OpenCodeEnterprise | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 213 | OpenHands | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 224 | substrate | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 232 | Unthinkable-AI- | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |

## modele/RAG (26)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 1 | paulaai2 | 1 | 5 | brak; scaffold Base44, zależności npm | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 53 | llama.cpp | 1 | 5 | MIT (ggml authors); `licenses/` osobno | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 72 | anything-llm | 1 | 5 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 78 | llama_index | 1 | 5 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 81 | maid | 1 | 5 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 4 | Knowledge-projects | 2 | 4 | brak w korzeniu; licencje upstream w środku | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 27 | High-Deep | 2 | 4 | brak; 47 submodułów upstream, część reference-only | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 106 | bisheng | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 113 | dify | 2 | 4 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 120 | FastGPT | 2 | 4 | NOASSERTION | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 124 | graphify | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 131 | lucidrag | 2 | 4 | Unlicense | wg decyzji w rejestrze; zweryfikować w pliku przed kopiowaniem | referencja projektowa |
| 133 | milvus | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 140 | ragflow | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 141 | reor | 2 | 4 | AGPL-3.0 | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 23 | Locally-XXX | 3 | 3 | **AGPL-3.0-only** (nakładka na locally-uncensored) | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 58 | langchain | 3 | 3 | MIT (LangChain, Inc.) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 163 | anx-reader | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 169 | awesome-opensource-ai | 3 | 3 | CC0-1.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 214 | openinterpreter | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 218 | promptfoo | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 226 | SuperAGI | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 230 | transformers | 3 | 3 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 13 | Super-Brain- | 4 | 2 | brak; pochodzenie `packages/*.b64` i referencji nieustalone | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 19 | Omega-X-Evolution- | 4 | 2 | Apache-2.0 (baza ShinkaEvolve) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 64 | MaxKB | 4 | 2 | **GPL-3.0** | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |

## ikony/dokumentacja (27)

| # | Repozytorium | Fala | Prio | Licencja | Decyzja licencyjna | Status |
|---|---|---|---|---|---|---|
| 5 | Projekt-ALETHEIA-AI- | 2 | 4 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 50 | material-design-icons | 2 | 4 | Apache-2.0 (Google) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 114 | Ed-AI | 2 | 4 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 139 | phidata | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 153 | zeroclaw | 2 | 4 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 10 | Matematyka | 3 | 3 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 11 | Art-Mat-Engine- | 3 | 3 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 24 | Genesis | 3 | 3 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 30 | n8n-nodes-futureagi | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 45 | MCQ-Generator-Using-Langchain-and-OpenAI | 3 | 3 | MIT (Gaurav-Jaiswal-1) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 69 | mathematics_dataset | 3 | 3 | Apache-2.0 (DeepMind) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | do wdrożenia |
| 208 | omega-x-neuromesh | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 210 | openai-cookbook | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 217 | Procesor-neuronowy | 3 | 3 | brak/nieustalona | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 231 | tuskbot | 3 | 3 | MIT | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 14 | Digital-Life | 4 | 2 | brak w root; licencje podkomponentów | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 16 | Problemy-milenijne | 4 | 1 | brak; `materiały źródłowe/` niezweryfikowane | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 17 | AI-New | 4 | 1 | brak; Mathlib Apache-2.0 upstream | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 36 | motion-forecasting | 4 | 1 | **CC BY-NC 4.0** | nie kopiować (copyleft/restrykcyjna): własny zamiennik albo zapora IPC/MCP | własna wersja do napisania |
| 40 | mini-mobile-7 | 4 | 1 | brak | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | do wdrożenia |
| 43 | mersenne-twister-predictor | 4 | 1 | **brak pliku LICENSE** | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | własna wersja do napisania |
| 56 | lean4 | 4 | 2 | Apache-2.0 (+ `LICENSES/`) | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 60 | hhvm | 4 | 1 | PHP License 3.01 + Zend Engine License 2.0 (brak zwykłego LICENSE) | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | odrzucone — nie wdrażać |
| 66 | MATS-Grants | 4 | 2 | **brak pliku LICENSE** (kod własny) | weryfikacja LICENSE w pliku przed jakimkolwiek kopiowaniem; do tego czasu referencja/własna wersja | referencja projektowa |
| 67 | mathlib4 | 4 | 2 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 68 | mathematics_in_lean | 4 | 1 | Apache-2.0 | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |
| 70 | mathematics_conjectures | 4 | 1 | Apache-2.0 (kod); dane/wagi CC BY 4.0 wg README | włączenie dozwolone z atrybucją i NOTICE, przypięta wersja | referencja projektowa |

## Następne kroki wdrożenia (punkt po punkcie na main)

1. Fala 1 rdzenia czatu/LLM: NewGPT, Llamatik, local-llms-on-android,
   llama.cpp, llmedge, localmind, hermes-mobile (intake LICENSE w pliku,
   PROVENANCE.md per komponent).
2. MCP: OMEGA-MCP-Server, mcp-context-forge, agent, mcpo, mobile-mcp.
3. Agenci/pamięć i modele/RAG: własny zamiennik AG2/MaxKB, langgraph,
   graphiti, llama_index jako wzorce, katalog modeli z Knowledge-projects.
4. Game Builder i App Builder: moduły zbudowane (JSON IR, walidatory,
   kreatory, eksportery, paczki .oxg/.oxa); komponenty z mapy dokładane
   falami jako adaptery/własne zamienniki.
5. Foto/wideo/głos: narzędzia zewnętrzne za zaporą (GPL) + własne
   zamienniki; TTS po intake licencji i zgodach głosowych.
6. Ikony/dokumentacja: material-design-icons z atrybucją, reszta referencja.
