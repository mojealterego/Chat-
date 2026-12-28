# Batch 006 — ocena ekosystemu

## Integralność i zakres

- 8 archiwów; CRC 8/8 PASS.
- 7 751 wpisów ZIP; 6 966 plików regularnych.
- 269 028 395 B archiwów; 267 231 257 B skompresowanych danych członków; 330 820 630 B po rozpakowaniu.
- SHA-256 wszystkich plików regularnych zapisano w osobnym inwentarzu.
- Preflight: 0 traversal, 0 ścieżek absolutnych, 0 symlinków, 0 wpisów szyfrowanych, 0 plików specjalnych, 0 kolizji NFC/casefold. Maksymalny współczynnik kompresji 104.38:1.
- Nie rozpakowano ani nie uruchomiono kodu. CRC i metadane ZIP nie są audytem bezpieczeństwa kodu.

## Rejestr i klasyfikacja

| Archiwum | Pliki | Wstępna ocena | SHA-256 |
|---|---:|---|---|
| universal-brain-main.zip | 42 | MIT code; weights CC BY-NC 4.0; neuroscience foundation model | `63c5a7bd96549ae72c3e07f8a57849d3eb501e0c5322fc43587211f9eb04e6bd` |
| universal-brain-model-main.zip | 9 | Aevov analysis/documentation; separate document/code terms; not Meta implementation | `acddc61478153336f08be4e2b44b0ac6b9bc4c57a4b3db1f61a3ef8fef87e1be` |
| Atomic-Chat-main.zip | 6150 | Apache-2.0; local AI Tauri app; multiple inference/RAG extensions | `e23a3292e3fbad8d8a9857d01d636878a64300da0f330c7e10039507977f036a` |
| episodic-memory-main.zip | 166 | MIT; Claude Code/Codex episodic memory, semantic search, SQLite, MCP | `07105de65d37fe5363a7d11fa3be83668fcba9d095b1e642501517db0e8f17c0` |
| heretic-master.zip | 105 | AGPL-3.0-or-later; training-free model modification; separate safety/license review | `f58532af9dcaf9076f46479533348e47ad2a14cc1575c0748ceb72df86b4f040` |
| pentest-labs-master.zip | 147 | MIT; isolated Docker/Kubernetes training labs; AI coach and terminal | `52aac4bc97c5662c49bfff29be1f6de5eaa56d08362ccaef2550aa7a7cde2f64` |
| PocketPentester-main.zip | 218 | Android offensive toolkit; README lists exploit/brute-force/auto-pwn; no root license found | `fd94c42678b77a67749505e929024b61ac47c96bc9a4e53ac5777a9732892fdd` |
| HTB-Certified-Penetration-Testing-Specialist-main.zip | 129 | CPTS study notes/cheatsheets; no root license found; preserve attribution | `0f2b45fbe9eb35274a7943efade675d82cfc398e54bbb7b3a45f2186a280a10` |

## Wnioski architektoniczne

### Atomic Chat
Kandydat do analizy lokalnej aplikacji AI: Tauri, silniki inferencji i rozszerzenia m.in. llama.cpp, MLX, vLLM, SGLang, TensorRT-LLM oraz RAG. Nie importować hurtowo. Najpierw audyt kontraktów, pobierania prebuilt core/binaries, platformowych adapterów, zależności i SBOM. Licencja repo: Apache-2.0.

### Episodic Memory
Ważny kandydat do warstwy pamięci epizodycznej: synchronizacja sesji Claude Code/Codex, semantyczne wyszukiwanie, SQLite/vec i MCP. Warunki akceptacji: allowlist ścieżek, zgody, redakcja sekretów, retencja, szyfrowanie lokalne, atomowe indeksowanie, usuwanie danych, blokady i testy współbieżności. Licencja MIT.

### Universal Brain Model (Meta)
Model domenowy dla EEG, MEG, iEEG, fMRI i fNIRS, nie ogólny chatbot. Kod MIT; README oznacza wagi CC BY-NC 4.0. Nie zatwierdzono wag do komercyjnego użycia.

### Universal Brain Model (Aevov)
Odrębny projekt analityczny, nie implementacja Meta. Jego LICENSE rozdziela warunki dla dokumentów i kodu. Zachować osobną provenance; nie scalać semantycznie z projektem Meta.

### Heretic
Narzędzie do modyfikacji modeli bez klasycznego treningu, AGPL-3.0-or-later. Wymaga analizy licencji, metod, benchmarków i wpływu na bezpieczeństwo/odmowy. Nie jest gotowym komponentem inferencji.

### Pentest Labs
Potencjalny wzorzec izolowanego środowiska szkoleniowego. Każda instancja musi mieć prywatną sieć, ograniczenia zasobów, TTL, egress policy i sprzątanie. Nie wystawiać celowo podatnych labów do Internetu i nie dawać autonomicznemu agentowi dostępu do obcych celów.

### Kwarantanna
- PocketPentester: README opisuje ofensywne moduły (auto-pwn, brute-force, exploity i payloady); brak przejrzanej licencji root. Kwarantanna jako runtime. Można rozważyć wyłącznie read-only diagnostykę po przeglądzie modułów i licencji.
- CPTS Study Reference: materiały szkoleniowe i cheat-sheets, brak widocznej licencji root. Nie kopiować treści do produktu bez ustalenia praw i atrybucji.

## Status per-file

SHA-256 wszystkich plików służy identyfikacji i wykrywaniu zmian. Nie oznacza odczytu, przeglądu, poprawy ani testu każdego pliku. Pełny review 6 966 plików pozostaje otwarty. Nie wykonano integracji.

## Następne bramy

- [ ] Pełny review per-file, priorytet: Atomic Chat i Episodic Memory.
- [ ] Audyt pobierania binariów, pluginów, hooków, MCP i zależności.
- [ ] SBOM i licencje dla każdego importowanego komponentu.
- [ ] Testy pamięci: path traversal, symlink escape, redakcja sekretów, usuwanie, concurrency, crash recovery.
- [ ] Testy izolacji labów: egress, container escape, TTL cleanup, limity zasobów.
- [ ] Heretic: ocena AGPL, benchmarków i regresji bezpieczeństwa.
- [ ] Universal Brain: osobna ocena neurodanych i ograniczeń wag.
- [ ] Integracja źródeł dopiero po sygnale „to już wszystko”.
