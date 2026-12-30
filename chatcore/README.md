# chatcore — rdzeń czatu/LLM (fala 1 integracji)

Kod własny, czysty Python stdlib, koszt 0 zł. Żaden kod repozytoriów
fali 1 nie jest kopiowany; pozycje MIT/Apache są wzorcem/referencją
do włączenia z atrybucją po przypięciu wersji, GPL i brak licencji
oznaczają własny zamiennik albo zaporę IPC/MCP
(`docs/FALA-1-INTEGRACJA.md`, 30/30 pozycji).

- `catalog.py` — katalog modeli GGUF: DeepSeek-R1 distill 1.5B/7B/14B
  (warunkowo: karta wariantu), Gemma 3 1B/4B (Gemma Terms),
  Granite 4.0 Micro/Tiny (Apache-2.0), Falcon-H1 0.5B/1.5B/3B
  (warunkowo: licencja wag do weryfikacji). SHA-256 do uzupełnienia
  przy intake wag; bez hasha model nie jest `ready`.
- `manager.py` — menedżer modeli: pobieranie wznawialne (`.part` +
  Range), weryfikacja SHA-256 fail-closed, kontrakt TokenStore
  (Android Keystore, token HF nigdy w pliku/repo).
- `chat.py` — czat lokalny: sesja, mock deterministyczny ze
  streamingiem, adapter kontraktowy llama.cpp z punktu 3
  (`gamebuilder/agents/engine.py`).
- `contracts.py` — kontrakty interfejsów modułów fali 1
  (ModelEngine, ChatGateway, McpClient, MemoryStore, RagIndex,
  VoiceEngine, AgentRuntime).

Testy: `python3 -m unittest discover -s chatcore/tests`
