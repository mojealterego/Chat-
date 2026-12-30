# Fala 3 integracji — status wdrożenia 95 pozycji (prio 3)

Zakres wykonalny bez kopiowania niezweryfikowanego kodu: każda pozycja ma
intake licencji z rejestru (`docs/COMPONENTS.md`), decyzję wdrożeniową
(włącz / własny zamiennik / zapora IPC-MCP / referencja), moduł docelowy,
kontrakt interfejsu i następny krok. Dane maszynowe:
`docs/fala-3-integracja.json`. **Pokrycie 95/95 zweryfikowane skryptem**
(`chatcore/tests/test_fala3.py` porównuje z `docs/integracja-wszystkich.json`).
Moduły fali 3 zaimplementowane jako kod własny w `chatcore/`:
`photo.py` (kontrakt edycji foto, parser EXIF, kolejka wsadowa — narzędzia
GPL tylko za zaporą IPC/MCP), `video.py` (kontrakt montażu, lista ujęć/EDL),
`assets.py` (rejestr assetów/dokumentacji z bramką licencji i NOTICE).

Decyzje: referencja projektowa (wzorzec, bez kopiowania kodu): 60; własny zamiennik zgodny z projektem: 20; zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować): 9; włączyć z atrybucją po przypięciu wersji: 6.
Moduły: agenci/pamięć: 27; głos: 14; rdzeń czatu/LLM: 12; ikony/dokumentacja: 10; modele/RAG: 8; App Builder: 8; MCP: 8; foto: 6; wideo: 1; Game Builder: 1.

| # | Repozytorium | Moduł | Licencja (intake) | Decyzja | Kontrakt | Następny krok |
|---|---|---|---|---|---|---|
| 9 | Server | rdzeń czatu/LLM | brak; opcjonalny `universal-brain` Meta FAIR | własny zamiennik zgodny z projektem | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 10 | Matematyka | ikony/dokumentacja | brak | własny zamiennik zgodny z projektem | AssetRegistry (chatcore/assets.py) | napisać własną implementację kontraktu |
| 11 | Art-Mat-Engine- | ikony/dokumentacja | brak | własny zamiennik zgodny z projektem | AssetRegistry (chatcore/assets.py) | napisać własną implementację kontraktu |
| 23 | Locally-XXX | modele/RAG | **AGPL-3.0-only** (nakładka na locally-uncensored) | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | RagIndex (chatcore/rag.py) | napisać własną implementację kontraktu / adapter IPC-MCP |
| 24 | Genesis | ikony/dokumentacja | brak | własny zamiennik zgodny z projektem | AssetRegistry (chatcore/assets.py) | napisać własną implementację kontraktu |
| 30 | n8n-nodes-futureagi | ikony/dokumentacja | MIT | włączyć z atrybucją po przypięciu wersji | AssetRegistry (chatcore/assets.py) | przypiąć wersję + NOTICE przy włączeniu |
| 31 | MyGirlGPT | głos | **brak** (upstream Synthintel0) | własny zamiennik zgodny z projektem | VoiceEngine (chatcore/voice.py) | napisać własną implementację kontraktu |
| 39 | MMVC_Trainer | głos | MIT | włączyć z atrybucją po przypięciu wersji | VoiceEngine (chatcore/voice.py) | przypiąć wersję + NOTICE przy włączeniu |
| 45 | MCQ-Generator-Using-Langchain-and-OpenAI | ikony/dokumentacja | MIT (Gaurav-Jaiswal-1) | referencja projektowa (wzorzec, bez kopiowania kodu) | AssetRegistry (chatcore/assets.py) | wdrożyć wzorzec we własnym kodzie |
| 58 | langchain | modele/RAG | MIT (LangChain, Inc.) | włączyć z atrybucją po przypięciu wersji | RagIndex (chatcore/rag.py) | przypiąć wersję + NOTICE przy włączeniu |
| 59 | langflow | App Builder | MIT (Langflow) | referencja projektowa (wzorzec, bez kopiowania kodu) | App IR (appbuilder/) | wdrożyć wzorzec we własnym kodzie |
| 63 | mcp | MCP | Apache-2.0 (IBM) | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 69 | mathematics_dataset | ikony/dokumentacja | Apache-2.0 (DeepMind) | włączyć z atrybucją po przypięciu wersji | AssetRegistry (chatcore/assets.py) | przypiąć wersję + NOTICE przy włączeniu |
| 154 | 500-AI-Agents-Projects | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 155 | Aether-Photo-Video- | wideo | brak/nieustalona | własny zamiennik zgodny z projektem | VideoTimeline / EDL (chatcore/video.py) | napisać własną implementację kontraktu |
| 156 | AgentGPT | agenci/pamięć | GPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu / adapter IPC-MCP |
| 157 | agents | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 158 | Agents-for-Humans-Hackathon | agenci/pamięć | MIT | włączyć z atrybucją po przypięciu wersji | AgentRuntime / MemoryStore (chatcore/rag.py) | przypiąć wersję + NOTICE przy włączeniu |
| 159 | aider | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 160 | aihub | rdzeń czatu/LLM | GPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | ChatGateway / ModelEngine | napisać własną implementację kontraktu / adapter IPC-MCP |
| 161 | alexandria-audiobook | głos | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 162 | amplio | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 163 | anx-reader | modele/RAG | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 164 | artemis | App Builder | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | App IR (appbuilder/) | wdrożyć wzorzec we własnym kodzie |
| 165 | AutoAgent | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 166 | AutoGPT | agenci/pamięć | NOASSERTION | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 167 | awesome-agent-skills | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 168 | awesome-free-llm-apis | rdzeń czatu/LLM | CC0-1.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 169 | awesome-opensource-ai | modele/RAG | CC0-1.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 170 | bark | głos | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 171 | book-to-skill | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 172 | CALL-E-Your-Code-Is-Calling-Hacktown | głos | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 173 | ChatDev | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 174 | chathub | rdzeń czatu/LLM | GPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | ChatGateway / ModelEngine | napisać własną implementację kontraktu / adapter IPC-MCP |
| 175 | chrome-devtools-mcp | MCP | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 176 | Cisza | rdzeń czatu/LLM | AGPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | ChatGateway / ModelEngine | napisać własną implementację kontraktu / adapter IPC-MCP |
| 177 | compose-multiplatform | App Builder | Apache-2.0 | włączyć z atrybucją po przypięciu wersji | App IR (appbuilder/) | przypiąć wersję + NOTICE przy włączeniu |
| 178 | computer-use-linux | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 179 | deep-research-agent | agenci/pamięć | brak/nieustalona | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 180 | Duix-Mobile | foto | NOASSERTION | własny zamiennik zgodny z projektem | PhotoEditQueue / EXIF (chatcore/photo.py) | napisać własną implementację kontraktu |
| 181 | element-x-android | rdzeń czatu/LLM | AGPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | ChatGateway / ModelEngine | napisać własną implementację kontraktu / adapter IPC-MCP |
| 182 | elevenlabs-python | głos | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 183 | example-remote-server | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 184 | firecrawl | rdzeń czatu/LLM | AGPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | ChatGateway / ModelEngine | napisać własną implementację kontraktu / adapter IPC-MCP |
| 185 | Flowise | agenci/pamięć | NOASSERTION | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 186 | future-agi | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 187 | gemini-notebook-mcp-cli | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 188 | git-mcp | MCP | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 189 | Gra-dla-par | Game Builder | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | JSON IR (gamebuilder/) | wdrożyć wzorzec we własnym kodzie |
| 190 | ImandraX-DGM- | agenci/pamięć | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 191 | InvokeAI | foto | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | PhotoEditQueue / EXIF (chatcore/photo.py) | wdrożyć wzorzec we własnym kodzie |
| 192 | ivr-llm | głos | brak/nieustalona | własny zamiennik zgodny z projektem | VoiceEngine (chatcore/voice.py) | napisać własną implementację kontraktu |
| 193 | JARVIS-2.0 | rdzeń czatu/LLM | brak/nieustalona | własny zamiennik zgodny z projektem | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 194 | JARVIS-Omega-Infinity | agenci/pamięć | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 195 | jetpack-camera-app | foto | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | PhotoEditQueue / EXIF (chatcore/photo.py) | wdrożyć wzorzec we własnym kodzie |
| 196 | kernel-browser-automation-starter | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 197 | llm-graph-builder | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 198 | MahaTTS | głos | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 199 | mobile-ai-agents | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 200 | n8n | App Builder | NOASSERTION | własny zamiennik zgodny z projektem | App IR (appbuilder/) | napisać własną implementację kontraktu |
| 201 | Nebius-x-NVIDIA-Global-AI-Hackathon | rdzeń czatu/LLM | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 202 | nightmare-mobile | foto | NOASSERTION | własny zamiennik zgodny z projektem | PhotoEditQueue / EXIF (chatcore/photo.py) | napisać własną implementację kontraktu |
| 203 | notebooklm-mcp | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 204 | ODYN-Diffusion-Android | foto | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | PhotoEditQueue / EXIF (chatcore/photo.py) | wdrożyć wzorzec we własnym kodzie |
| 205 | Omega-Hypercore | agenci/pamięć | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 206 | OMEGA-X | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 207 | OMEGA-X-ANDROID-SECURITY-ABSOLUTE-FRONTIER-2026-2027- | App Builder | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | App IR (appbuilder/) | wdrożyć wzorzec we własnym kodzie |
| 208 | omega-x-neuromesh | ikony/dokumentacja | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AssetRegistry (chatcore/assets.py) | wdrożyć wzorzec we własnym kodzie |
| 209 | OmniMAS-Advanced | agenci/pamięć | brak/nieustalona | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 210 | openai-cookbook | ikony/dokumentacja | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AssetRegistry (chatcore/assets.py) | wdrożyć wzorzec we własnym kodzie |
| 211 | opencode | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 212 | OpenCodeEnterprise | agenci/pamięć | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 213 | OpenHands | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 214 | openinterpreter | modele/RAG | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 215 | OpenLLM | rdzeń czatu/LLM | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 216 | packages | głos | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 217 | Procesor-neuronowy | ikony/dokumentacja | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | AssetRegistry (chatcore/assets.py) | wdrożyć wzorzec we własnym kodzie |
| 218 | promptfoo | modele/RAG | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 219 | RayCodes_Breeze_TTS_2 | głos | brak/nieustalona | własny zamiennik zgodny z projektem | VoiceEngine (chatcore/voice.py) | napisać własną implementację kontraktu |
| 220 | ride-voice-agent | głos | brak/nieustalona | własny zamiennik zgodny z projektem | VoiceEngine (chatcore/voice.py) | napisać własną implementację kontraktu |
| 221 | sim | App Builder | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | App IR (appbuilder/) | wdrożyć wzorzec we własnym kodzie |
| 222 | simplex-chat | rdzeń czatu/LLM | AGPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | ChatGateway / ModelEngine | napisać własną implementację kontraktu / adapter IPC-MCP |
| 223 | Stable-Diffusion-KMP | foto | AGPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | PhotoEditQueue / EXIF (chatcore/photo.py) | napisać własną implementację kontraktu / adapter IPC-MCP |
| 224 | substrate | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 225 | sugar-mcp | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 226 | SuperAGI | modele/RAG | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 227 | TaskingAI | App Builder | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | App IR (appbuilder/) | wdrożyć wzorzec we własnym kodzie |
| 228 | termux-app | App Builder | NOASSERTION | własny zamiennik zgodny z projektem | App IR (appbuilder/) | napisać własną implementację kontraktu |
| 229 | tortoise-tts | głos | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 230 | transformers | modele/RAG | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 231 | tuskbot | ikony/dokumentacja | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AssetRegistry (chatcore/assets.py) | wdrożyć wzorzec we własnym kodzie |
| 232 | Unthinkable-AI- | agenci/pamięć | brak/nieustalona | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 233 | USB-Uncensored-LLM | rdzeń czatu/LLM | brak/nieustalona | własny zamiennik zgodny z projektem | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 234 | voice-builder | głos | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 235 | VoxCPM2_portable | głos | brak/nieustalona | własny zamiennik zgodny z projektem | VoiceEngine (chatcore/voice.py) | napisać własną implementację kontraktu |

Zasady: nic niezweryfikowanego nie kopiować; GPL/AGPL/LGPL/BSL/CC BY-NC
tylko za zaporą IPC/MCP albo własny zamiennik; MIT/Apache/BSD/CC0 z atrybucją
i przypiętą wersją; oryginały repozytoriów bez zmian; koszt 0 zł.
