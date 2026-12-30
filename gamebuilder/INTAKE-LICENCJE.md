# Punkt 1 planu MVP — intake i licencje: status

Data: 2026-12-30. Zasada: nie kopiujemy kodu bez zweryfikowanej
licencji w pliku LICENSE źródła; GPL tylko za zaporą IPC/MCP;
oryginały repozytoriów bez zmian. Ten punkt wykonano w zakresie
możliwym bez pobierania cudzych repozytoriów: fundament (JSON IR +
walidator) jest kodem własnym i nie zależy od żadnego z poniższych
komponentów, więc budowa nie czeka na intake.

## Do zweryfikowania przed użyciem (intake)

| Komponent | Deklarowana licencja (z dokumentów) | Status |
|---|---|---|
| everything-game-dev-code | MIT | do intake: LICENSE w pliku, commit, zakres użycia (role/reguły) |
| awesome-gamedev-agent-skills | Apache-2.0 | do intake: LICENSE, NOTICE, zakres (router/skille) |
| OpenGame (nexu-io) | Apache-2.0 | do intake: LICENSE, zakres (szablony/studio) |
| GameFactory-3A (OpenDCAI) | Apache-2.0 | do intake: LICENSE, zakres (adaptery/VFX) |
| walker (+ godogen) | LICENSE.md 1 077 B, treść niezweryfikowana | **nie kopiować** do weryfikacji treści LICENSE |
| WASD-Engine | GPL-3.0-only | tylko wzorzec Cordis; kod wyłącznie za zaporą IPC/MCP, rdzeń własny |
| Chatterbox TTS | MIT | do intake przed punktem 8 (audio lokalne) |
| Qwen3-TTS | Apache-2.0 | do intake przed punktem 8 |
| Kokoro-82M | Apache-2.0 | do intake przed punktem 8 |
| Steam Audio | Apache-2.0 | do intake przed punktem 8 |
| Piper TTS | GPL-3.0 (deklarowane) | tylko proces zewnętrzny za zaporą IPC, kod nigdy w aplikacji; głosy mają własne licencje — intake przed użyciem |
| Oboe | Apache-2.0 (deklarowane) | do intake przed zależnością NDK/prefab w aplikacji Android |

## Zablokowane w eksporcie komercyjnym (decyzje ze scalenia)

- Hunyuan3D — licencja wyłącza UE/UK/Koreę Płd.
- XTTS-v2 — CPML, niekomercyjna.
- Fish Audio S2-Pro — Research License, płatna komercyjna.

## Co zostaje z punktu 1

Intake czterech repo OMNI-FORGE i weryfikacja LICENSE walkera
wymagają pobrania/odczytu źródeł i zapisania w `intake/` decyzji
z SHA-256 i zakresem użycia — do wykonania, zanim którykolwiek
z tych komponentów wejdzie do kodu. Do tego czasu obowiązuje:
wzorce tak, kod nie.
