# Fala 1 integracji — status wdrożenia 30 pozycji

Zakres wykonalny bez kopiowania niezweryfikowanego kodu: każda pozycja ma
intake licencji z rejestru (`docs/COMPONENTS.md`), decyzję wdrożeniową
(włącz / własny zamiennik / zapora IPC-MCP / referencja), moduł docelowy
i kontrakt interfejsu (`chatcore/contracts.py`). Dane maszynowe:
`docs/fala-1-integracja.json`. Rdzeń czatu/LLM fali 1 zaimplementowany
jako kod własny w `chatcore/` (katalog GGUF, menedżer modeli, czat).

| # | Repozytorium | Moduł | Licencja (intake) | Decyzja | Kontrakt | Następny krok |
|---|---|---|---|---|---|---|
| 1 | paulaai2 | modele/RAG | brak; scaffold Base44, zależności npm | własny zamiennik zgodny z projektem | RagIndex / ModelEngine | napisać własną implementację kontraktu |
| 2 | Omega-Atomic-Chat | rdzeń czatu/LLM | LICENSE jest, typ **niezweryfikowany**; third-party osobno | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 3 | OMEGA-MCP-Server | MCP | brak (`private: true`) | własny zamiennik zgodny z projektem | McpClient | napisać własną implementację kontraktu |
| 25 | Omega-Chat | rdzeń czatu/LLM | brak | własny zamiennik zgodny z projektem | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 52 | localmind | MCP | MIT (Abdul Momin Sakib) | włączyć z atrybucją po przypięciu wersji | McpClient | przypiąć wersję + NOTICE przy włączeniu |
| 53 | llama.cpp | modele/RAG | MIT (ggml authors); `licenses/` osobno | włączyć z atrybucją po przypięciu wersji | RagIndex / ModelEngine | przypiąć wersję + NOTICE przy włączeniu |
| 55 | llmedge | głos | Apache-2.0; submoduły llama/whisper/stable-diffusion.cpp osobno | włączyć z atrybucją po przypięciu wersji | VoiceEngine | przypiąć wersję + NOTICE przy włączeniu |
| 61 | hermes-mobile | agenci/pamięć | Apache-2.0 | włączyć z atrybucją po przypięciu wersji | AgentRuntime / MemoryStore | przypiąć wersję + NOTICE przy włączeniu |
| 71 | agent | MCP | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient | wdrożyć wzorzec we własnym kodzie |
| 72 | anything-llm | modele/RAG | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 73 | Box | App Builder | NOASSERTION | własny zamiennik zgodny z projektem | App IR (appbuilder/) | napisać własną implementację kontraktu |
| 74 | engram | MCP | NOASSERTION | własny zamiennik zgodny z projektem | McpClient | napisać własną implementację kontraktu |
| 75 | gallery | rdzeń czatu/LLM | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 76 | graphiti | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore | wdrożyć wzorzec we własnym kodzie |
| 77 | Kai | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore | wdrożyć wzorzec we własnym kodzie |
| 78 | llama_index | modele/RAG | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 79 | Llamatik | głos | MIT | włączyć z atrybucją po przypięciu wersji | VoiceEngine | przypiąć wersję + NOTICE przy włączeniu |
| 80 | local-llms-on-android | rdzeń czatu/LLM | MIT | włączyć z atrybucją po przypięciu wersji | ChatGateway / ModelEngine | przypiąć wersję + NOTICE przy włączeniu |
| 81 | maid | modele/RAG | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | RagIndex / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 82 | maskan | rdzeń czatu/LLM | GPL-3.0 | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | ChatGateway / ModelEngine | napisać własną implementację kontraktu |
| 83 | mcp-context-forge | MCP | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient | wdrożyć wzorzec we własnym kodzie |
| 84 | NewGPT | MCP | brak/nieustalona | własny zamiennik do czasu weryfikacji LICENSE | McpClient | napisać własną implementację kontraktu |
| 85 | OGAM | głos | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | VoiceEngine | wdrożyć wzorzec we własnym kodzie |
| 86 | ollama | rdzeń czatu/LLM | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 87 | oxproxion | rdzeń czatu/LLM | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 88 | PhoneClaw | agenci/pamięć | Apache-2.0 | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore | wdrożyć wzorzec we własnym kodzie |
| 89 | pocketpal-ai | rdzeń czatu/LLM | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | ChatGateway / ModelEngine | wdrożyć wzorzec we własnym kodzie |
| 90 | Rivo-Agent-Application | agenci/pamięć | MIT | referencja projektowa (wzorzec, bez kopiowania kodu) | AgentRuntime / MemoryStore | wdrożyć wzorzec we własnym kodzie |
| 91 | saient | foto | brak/nieustalona | własny zamiennik zgodny z projektem | VoiceEngine nie; moduł foto — kontrakt obrazu do fali foto | napisać własną implementację kontraktu |
| 92 | Uncensored-Local-AI-Multiplatform | rdzeń czatu/LLM | brak/nieustalona | własny zamiennik zgodny z projektem | ChatGateway / ModelEngine | napisać własną implementację kontraktu |

## Zasady

- MIT/Apache-2.0: włączenie tylko z atrybucją, NOTICE i przypiętą wersją; do tego czasu wzorzec wdrażamy własnym kodem.
- GPL/AGPL/LGPL oraz brak/niejasna licencja: nie kopiować — własny zamiennik albo zapora IPC/MCP.
- Oryginalne repozytoria bez zmian; sekrety nigdy nie kopiowane (tylko nazwy plików); koszt 0 zł.
- Pokrycie fali 1: 30/30 pozycji ze statusem, decyzją, modułem i kontraktem.
