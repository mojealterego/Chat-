# Intake: Architektura Nowego Silnika AI 2027 (1)

- Plik: `Architektura Nowego Silnika AI 2027 _1_.pdf`
- Data intake: 2026-12-30
- Rozmiar: 504063 B, 68 stron A4
- SHA-256: `104cbe2168bff693707da9c7726ef5350b2ebb6e5cf2344d0b727a35097ee5a9`
- Decyzja: **referencja / priorytet 3** (wzorce transakcyjne i RQL: priorytet 4)
- PDF nie trafia na main; ten plik jest jego rozpiską.

## Treść / struktura

1. Tytuł roboczy dokumentu: kompleksowa architektura natywnego silnika
   **Aetheris Engine** (Rust / wgpu / MCP 3.0): deterministyczny ECS,
   potok renderowania 3DGS/SCGI, transakcyjny sandbox STM oraz
   wieloagentowa orkiestracja LLM.
2. Analiza planów silników gier na 2027 r.: Unreal Engine 6, Unity 7,
   Godot 4.6–4.9, Bevy, O3DE; DirectX Shader Model 6.10 LinAlg,
   3D/4D Gaussian Splatting, ekosystem Rust (rustc, wgpu, egui/eframe,
   tokio, rmcp).
3. Architektura Aetheris w 4 crate'ach Cargo:
   - `aetheris-core` — deterministyczny ECS, hashowanie FNV-1a stanu
     sceny, transakcyjny dziennik zmian (migawki, undo/redo, audyt),
     kompaktowy język zapytań sceny RQL oszczędzający tokeny LLM;
   - `aetheris-render` — kamera orbitalna, wsad renderujący (siatka,
     sześciany, sfery, światła, chmury splatów 3DGS sortowane
     od tyłu do przodu), kalkulator/metadane kompresji neuronowej
     NTC i budżetu shaderów LinAlg (stub);
   - `aetheris-agent` — rejestr narzędzi bez `eval` (RQL, spawn,
     transform, materiał, SCGI, undo, diagnostyka, NTC),
     orkiestrator 4 ról (Planner, SceneArchitect, ShaderEngineer,
     QaAuditor), konfiguracja LLM lokalny/chmura z trybem offline,
     serwer MCP JSON-RPC 2.0 przez stdin/stdout;
   - `aetheris-editor` — binarka egui/eframe: viewport 3D, hierarchia
     sceny, inspektor właściwości, historia transakcji, telemetria
     NTC, okno czatu agentowego; tryb bezgłowy `--mcp-stdio`.
4. Pełny kod źródłowy każdego pliku projektu (Cargo workspace,
   `license = "MIT OR Apache-2.0"` w metadanych workspace),
   shader WGSL `splat_pbr.wgsl`, instrukcja `cargo build --release`.
5. Uwagi kompatybilności (eframe App::update/App::ui) i rozbudowa
   2027: podłączenie shadera do wgpu, natywne LinAlg, SDK rmcp.
6. Cytowane prace: 29 pozycji (linki do artykułów i dokumentacji).

## Analiza krytyczna

- Wszystkie wersje, daty premier i parametry rynkowe (UE 6, Unity 7,
  Godot 4.6–4.8, rustc 1.100.1, wgpu 31, egui 0.34, tokio 1.54,
  rmcp 3.0, „MCP 3.0", SM 6.10, daty grudzień 2026) są
  **twierdzeniami dokumentu, niezweryfikowanymi niezależnie**.
  Żadna wersja nie wchodzi do Chat+ z papieru — tylko po czystym
  buildzie i sprawdzeniu u źródła, jak przy Game Builderze.
- Kod z PDF **nie został przez nas skompilowany ani uruchomiony**;
  deklaracja „kompilowalny projekt" jest twierdzeniem dokumentu.
  Sam dokument przyznaje, że SCGI/NTC/LinAlg to aproksymacje
  i stuby, a shader WGSL nie jest podłączony do potoku GPU.
- Nowy silnik desktopowy (egui) konkurujący z Godotem jest sprzeczny
  z przyjętą architekturą Chat+: jeden silnik produkcyjny Godot,
  Android/Web, start 0 zł. Aetheris jako produkt = rozproszenie.
- Wartościowe i zgodne z Chat+: transakcyjny dziennik zmian
  z undo/redo i hashem stanu (sandbox agentów), kompaktowe zapytania
  sceny oszczędzające tokeny, rejestr narzędzi bez `eval`,
  deterministyczny stan sceny, MCP przez stdio lokalnie.
  Większość już mamy (runtime agentów, walidatory, MCP klient);
  brakuje dziennika transakcji JSON IR i zapytań typu RQL.

## Decyzja

- **Do implementacji (własny kod, wzorzec):** dziennik transakcji
  JSON IR Game/App Buildera (migawki, undo/redo, hash stanu,
  audyt agenta) oraz kompaktowe zapytania sceny/projektu dla LLM.
- **Referencja:** struktura crate'ów, ECS, viewport/inspektor,
  serwer MCP stdio — jako materiał porównawczy, nie kod do kopiowania.
- **Odrzucone:** budowa osobnego silnika Aetheris, potok
  wgpu/3DGS/SCGI/NTC/LinAlg w MVP, wersje zależności z dokumentu.
- Licencja: metadane kodu w PDF deklarują MIT OR Apache-2.0, ale
  pochodzenia dokumentu nie weryfikowano — kodu z PDF nie kopiujemy,
  wzorce implementujemy własnym kodem.
