# Scalenie PDF: Silnik AI 2027 i Gemini-OpenAI Bridge z Chat+

Data: 2026-12-30. Intake: `intake/architektura-silnika-ai-2027-1/`,
`intake/architektura-silnika-ai-2027-2/` (duplikat wariantowy),
`intake/gemini-openai-bridge/`. Twierdzenia dokumentów (wersje,
modele, ceny, daty) nie są faktami zweryfikowanymi.

## Werdykt per dokument

1. **Architektura Nowego Silnika AI 2027 (1)** — referencja / 3.
   Aetheris Engine (Rust/wgpu/egui, ECS, 3DGS/SCGI, MCP stdio)
   nie zastępuje Godota ani nie staje się drugim silnikiem Chat+.
   Wchodzą wzorce: dziennik transakcji z undo/redo i hashem stanu,
   kompaktowe zapytania sceny oszczędzające tokeny.
2. **Architektura Nowego Silnika AI 2027 (2)** — duplikat / 1.
   Ten sam dokument, drobne różnice redakcyjne i stałych kodu.
   Kanoniczny jest wariant (1); (2) tylko zarejestrowany hashem.
3. **Ulepszenie Projektu Gemini-OpenAI Bridge** — własny
   zamiennik / 4. Płatny most Gemini+OpenAI nie jest rdzeniem;
   wchodzą wzorce opcjonalnego adaptera chmurowego BYOK za bramką
   kosztu. Modele, ceny i daty z dokumentu wymagają weryfikacji
   u źródła przed jakimkolwiek użyciem.

## Scalenie z istniejącą architekturą

| Element dokumentu | Stan w Chat+ | Decyzja |
|---|---|---|
| Rejestr narzędzi bez eval, role agentów | runtime agentów + orkiestracja ról | już jest, bez zmian |
| Serwer MCP JSON-RPC stdio | klient MCP + mock, kontrakt Android | referencja; serwer lokalny opcjonalnie |
| Dziennik transakcji, undo/redo, hash stanu | audyt z łańcuchem hashy, brak undo projektów | **wdrożyć**: transakcje JSON IR Game/App |
| Zapytania RQL oszczędzające tokeny | brak; agenci dostają cały JSON IR | **wdrożyć**: kompaktowe zapytania projektu |
| ECS, wgpu, 3DGS/SCGI/NTC, egui | Godot Tryb 0, eksport .tscn | odrzucone w MVP |
| Pipeline wyszukiwanie→synteza→ekstrakcja | workflow + RAG lokalny | wzorzec dla trybu chmurowego |
| Adaptery Gemini/OpenAI, Responses API | katalog GGUF lokalny, mock | **wdrożyć jako BYOK opcjonalny**, domyślnie off |
| Budżet czasu/kosztu, circuit breaker, retry | confirmOverUsd, limity runtime | **wdrożyć** w adapterze chmurowym |
| Cache wyszukiwania, limit fan-out | cache brak | **wdrożyć** z adapterem |
| OAuth 2.1/PKCE, tunel, OpenAPI publiczne | brak ekspozycji publicznej | tylko świadomy tryb zdalny, nie MVP |
| Bezpieczny odczyt sandboxa (dir_fd) | walidacja paczek, traversal fail-closed | **wdrożyć** wzorzec przy imporcie plików |
| Klucze API | Keystore, sekrety poza repo | BYOK, nigdy w repo/logach/APK |

## Kolejność wdrożenia (po bieżących bramkach wydania)

1. Dziennik transakcji JSON IR: migawki, undo/redo, hash stanu,
   audyt agenta — Game i App Builder, testy.
2. Kompaktowe zapytania projektu dla LLM (odpowiednik RQL):
   selekcja scen/ekranów/węzłów zamiast całego dokumentu.
3. Adapter chmurowy BYOK (kontrakt dostawcy, budżet czasu/kosztu,
   confirmOverUsd, circuit breaker, walidacja wyjścia, cache
   wyszukiwania) — domyślnie wyłączony, modele konfigurowalne
   i weryfikowane u źródła, klucze tylko w Keystore/env.
4. Bezpieczny odczyt plików importu wzorcem dir_fd/O_NOFOLLOW
   tam, gdzie platforma na to pozwala.

Bez LICENSE, zgodnie z decyzją Andrzeja. Kod z PDF-ów nie jest
kopiowany; wzorce implementujemy własnym kodem.
