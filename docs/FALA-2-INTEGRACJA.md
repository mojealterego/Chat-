# Fala 2 integracji — status wdrożenia 79 pozycji (prio 4)

Zakres wykonalny bez kopiowania niezweryfikowanego kodu: każda pozycja ma
intake licencji z rejestru (`docs/COMPONENTS.md`), decyzję wdrożeniową
(włącz / własny zamiennik / zapora IPC-MCP / referencja), moduł docelowy
i kontrakt interfejsu. Dane maszynowe: `docs/fala-2-integracja.json`.
Moduły fali 2 zaimplementowane jako kod własny w `chatcore/`:
`mcp.py` (MCP klient JSON-RPC + mock serwer), `rag.py` (lekki indeks
wektorowy RAG + pamięć — zamiennik MaxKB/chroma/milvus/ragflow),
`voice.py` (kontrakt STT/TTS, mock offline, zgody głosowe).

Decyzje: referencja projektowa (wzorzec, bez kopiowania kodu): 33; własny zamiennik zgodny z projektem: 26; włączyć z atrybucją po przypięciu wersji: 13; zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować): 6; referencja projektowa; treści tylko z atrybucją CC-BY: 1.

| # | Repozytorium | Moduł | Licencja (intake) | Decyzja | Kontrakt | Następny krok |
|---|---|---|---|---|---|---|
| 4 | Knowledge-projects | modele/RAG | brak w korzeniu; licencje upstream w środku | własny zamiennik zgodny z projektem | RagIndex (chatcore/rag.py) | napisać własną implementację kontraktu |
| 5 | Projekt-ALETHEIA-AI- | ikony/dokumentacja | brak | własny zamiennik zgodny z projektem | asset/dokumentacja (NOTICE) | napisać własną implementację kontraktu |
| 6 | ocaf-runtime | agenci/pamięć | brak pliku; `Cargo.toml` MIT; `vendor/` EPL-2.0 OR Apache-2.0 | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 7 | Omnitemporal-memory | agenci/pamięć | brak | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 8 | Ai-game-factory | Game Builder | brak; `FLOOT-SOURCE-SNAPSHOT.md` do audytu | własny zamiennik zgodny z projektem | JSON IR (gamebuilder/) | napisać własną implementację kontraktu |
| 21 | LoLa-AI | rdzeń czatu/LLM | brak | własny zamiennik zgodny z projektem | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 22 | OMEGA-Fusion | App Builder | brak | własny zamiennik zgodny z projektem | App IR (appbuilder/) | napisać własną implementację kontraktu |
| 26 | chat-ui | rdzeń czatu/LLM | Apache-2.0 (Hugging Face) | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 27 | High-Deep | modele/RAG | brak; 47 submodułów upstream, część reference-only | własny zamiennik zgodny z projektem | RagIndex (chatcore/rag.py) | napisać własną implementację kontraktu |
| 37 | mobile-use | agenci/pamięć | Apache-2.0 + NOTICE | włączyć z atrybucją po przypięciu wersji | AgentRuntime / MemoryStore (chatcore/rag.py) | przypiąć wersję + NOTICE przy włączeniu |
| 38 | mobile-mcp | MCP | Apache-2.0 | włączyć z atrybucją po przypięciu wersji | McpClient (chatcore/mcp.py) | przypiąć wersję + NOTICE przy włączeniu |
| 41 | MetaGPT | agenci/pamięć | MIT | włączyć z atrybucją po przypięciu wersji | AgentRuntime / MemoryStore (chatcore/rag.py) | przypiąć wersję + NOTICE przy włączeniu |
| 46 | mcpo | MCP | MIT (Open WebUI) | włączyć z atrybucją po przypięciu wersji | McpClient (chatcore/mcp.py) | przypiąć wersję + NOTICE przy włączeniu |
| 48 | MCP-Server-Eleven-Labs | MCP | MIT (fotografandrzejmikulski-bit) | włączyć z atrybucją po przypięciu wersji | McpClient (chatcore/mcp.py) | przypiąć wersję + NOTICE przy włączeniu |
| 50 | material-design-icons | ikony/dokumentacja | Apache-2.0 (Google) | włączyć z atrybucją po przypięciu wersji | asset/dokumentacja (NOTICE) | przypiąć wersję + NOTICE przy włączeniu |
| 54 | LocalAI | głos | MIT (Ettore Di Giacinto) | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 57 | langgraph | agenci/pamięć | MIT (LangChain, Inc.) | włączyć z atrybucją po przypięciu wersji | AgentRuntime / MemoryStore (chatcore/rag.py) | przypiąć wersję + NOTICE przy włączeniu |
| 62 | mcp-coding-agent | MCP | **brak pliku LICENSE** (kod własny) | własny zamiennik zgodny z projektem | McpClient (chatcore/mcp.py) | napisać własną implementację kontraktu |
| 93 | activepieces | App Builder | NOASSERTION | własny zamiennik zgodny z projektem | App IR (appbuilder/) | napisać własną implementację kontraktu |
| 94 | Ageni-AI-mojealterego | agenci/pamięć | brak/nieustalona | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 95 | Agent-Android | MCP | brak/nieustalona | własny zamiennik zgodny z projektem | McpClient (chatcore/mcp.py) | napisać własną implementację kontraktu |
| 96 | agent-framework | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 97 | Agent-God-Level-Omega | MCP | brak/nieustalona | własny zamiennik zgodny z projektem | McpClient (chatcore/mcp.py) | napisać własną implementację kontraktu |
| 98 | agenticSeek | agenci/pamięć | GPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 99 | agents-voice | głos | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 100 | agentskills | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 101 | Android-Agent- | agenci/pamięć | brak/nieustalona | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 102 | Android-AI-Studio | wideo | brak/nieustalona | własny zamiennik zgodny z projektem | kontrakt wideo (moduł wideo) | napisać własną implementację kontraktu |
| 103 | AURELIS-AI | rdzeń czatu/LLM | NOASSERTION | własny zamiennik zgodny z projektem | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 104 | autogen | agenci/pamięć | CC-BY-4.0 | referencja projektowa; treści tylko z atrybucją CC-BY | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 105 | awesome-mcp-servers | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 106 | bisheng | modele/RAG | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 107 | breeze-tts | głos | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 108 | claude-code-android | App Builder | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | App IR (appbuilder/) | wdrożyć wzorzec we własnym kodzie |
| 109 | codex | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 110 | Codex-Android | agenci/pamięć | brak/nieustalona | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 111 | crewAI | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 112 | DesktopCommanderMCP | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 113 | dify | modele/RAG | NOASSERTION | własny zamiennik zgodny z projektem | RagIndex (chatcore/rag.py) | napisać własną implementację kontraktu |
| 114 | Ed-AI | ikony/dokumentacja | brak/nieustalona | własny zamiennik zgodny z projektem | asset/dokumentacja (NOTICE) | napisać własną implementację kontraktu |
| 115 | elevenlabs-android | głos | MIT | włączyć z atrybucją po przypięciu wersji | VoiceEngine (chatcore/voice.py) | przypiąć wersję + NOTICE przy włączeniu |
| 116 | elevenlabs-mcp | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 117 | enklayve | rdzeń czatu/LLM | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 118 | episodic-memory | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 119 | ext-skills | MCP | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 120 | FastGPT | modele/RAG | NOASSERTION | własny zamiennik zgodny z projektem | RagIndex (chatcore/rag.py) | napisać własną implementację kontraktu |
| 121 | firecrawl-mcp-server | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 122 | github-mcp-server | MCP | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 123 | gpt_mobile | rdzeń czatu/LLM | GPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 124 | graphify | modele/RAG | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 125 | honcho | agenci/pamięć | AGPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 126 | layla-sdk | rdzeń czatu/LLM | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 127 | Librechat-Mobile | rdzeń czatu/LLM | MIT | włączyć z atrybucją po przypięciu wersji | ChatGateway / ModelEngine | przypiąć wersję + NOTICE przy włączeniu |
| 128 | Local-Diffusion | foto | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | kontrakt obrazu (moduł foto, fala foto) | wdrożyć wzorzec we własnym kodzie |
| 129 | local-dream | foto | NOASSERTION | własny zamiennik zgodny z projektem | kontrakt obrazu (moduł foto, fala foto) | napisać własną implementację kontraktu |
| 130 | locally-uncensored | agenci/pamięć | AGPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 131 | lucidrag | modele/RAG | Unlicense | włączyć z atrybucją po przypięciu wersji | RagIndex (chatcore/rag.py) | przypiąć wersję + NOTICE przy włączeniu |
| 132 | mcp-toolbox | MCP | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 133 | milvus | modele/RAG | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 134 | Omega-Studio | agenci/pamięć | Apache-2.0 | włączyć z atrybucją po przypięciu wersji | AgentRuntime / MemoryStore (chatcore/rag.py) | przypiąć wersję + NOTICE przy włączeniu |
| 135 | omega7-messenger | rdzeń czatu/LLM | brak/nieustalona | własny zamiennik zgodny z projektem | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 136 | OmniVoice | głos | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 137 | open-router-android-client | rdzeń czatu/LLM | MIT | włączyć z atrybucją po przypięciu wersji | ChatGateway / ModelEngine | przypiąć wersję + NOTICE przy włączeniu |
| 138 | OpenVoice | głos | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 139 | phidata | ikony/dokumentacja | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | asset/dokumentacja (NOTICE) | wdrożyć wzorzec we własnym kodzie |
| 140 | ragflow | modele/RAG | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 141 | reor | modele/RAG | AGPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | RagIndex (chatcore/rag.py) | napisać własną implementację kontraktu |
| 142 | rust-sdk | MCP | NOASSERTION | własny zamiennik zgodny z projektem | McpClient (chatcore/mcp.py) | napisać własną implementację kontraktu |
| 143 | sannabotapp | głos | brak/nieustalona | własny zamiennik zgodny z projektem | VoiceEngine (chatcore/voice.py) | napisać własną implementację kontraktu |
| 144 | SillyTavern | rdzeń czatu/LLM | AGPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 145 | stable-diffusion.cpp | foto | MIT | włączyć z atrybucją po przypięciu wersji | kontrakt obrazu (moduł foto, fala foto) | przypiąć wersję + NOTICE przy włączeniu |
| 146 | sugar | agenci/pamięć | NOASSERTION | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 147 | THOR-AI | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore (chatcore/rag.py) | wdrożyć wzorzec we własnym kodzie |
| 148 | ToolNeuron | rdzeń czatu/LLM | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 149 | Uncensored-Local-Studio | głos | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 150 | unsloth | rdzeń czatu/LLM | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 151 | VoxCPM | głos | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine (chatcore/voice.py) | wdrożyć wzorzec we własnym kodzie |
| 152 | ZeroAI | agenci/pamięć | NOASSERTION | własny zamiennik zgodny z projektem | AgentRuntime / MemoryStore (chatcore/rag.py) | napisać własną implementację kontraktu |
| 153 | zeroclaw | ikony/dokumentacja | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | asset/dokumentacja (NOTICE) | wdrożyć wzorzec we własnym kodzie |

## Zasady

- MIT/Apache-2.0/Unlicense: włączenie tylko z atrybucją, NOTICE i przypiętą wersją; do tego czasu wzorzec wdrażamy własnym kodem.
- GPL/AGPL/LGPL oraz brak/niejasna licencja (NOASSERTION): nie kopiować — własny zamiennik albo zapora IPC/MCP.
- Oryginalne repozytoria bez zmian; sekrety nigdy nie kopiowane (tylko nazwy plików); koszt 0 zł.
- Pokrycie fali 2: 79/79 pozycji ze statusem, decyzją, modułem i kontraktem (zweryfikowane skryptem względem `docs/integracja-wszystkich.json`).
