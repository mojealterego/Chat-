# Rejestr komponentów Chat+

Stan na 30.12.2026. Decyzja Andrzeja: w skład projektu Chat+ (repo
`mojealterego/Chat-`) wchodzą repozytoria i paczki wymienione poniżej oraz
treść PDF-ów, które Andrzej prześle — rozpisywana od razu w tym repozytorium
(procedura: `intake/README.md`). Komponenty niezgodne licencyjnie nie są
kopiowane — zastępuje je własna wersja zgodna z projektem, odnotowana
w kolumnie „Decyzja”. Oryginalne repozytoria źródłowe zostają bez zmian;
Chat- tylko czyta i kopiuje z nich.

Inwentaryzacja 30.12.2026: **wszystkie 18 repozytoriów jest dostępnych**
przez instalację GitHub — żadne nie zwróciło 404 (w tym `Digital-Life`
i `Knowledge-projects`, wcześniej niedostępne). `ai-game-builder` podano
dwukrotnie — liczony raz. Priorytet: 5 = najwyższy.

## Tabela komponentów

| # | Repozytorium | HEAD main | Język / rozmiar | Licencja | Co wnosi do Chat+ | Decyzja / integracja | Prio |
|---|---|---|---|---|---|---|---|
| 1 | paulaai2 | `472d1d5` 30.12 | JS/React + Kotlin, ~216 plików | brak; scaffold Base44, zależności npm | brakująca warstwa czatu: kontrakt routingu modeli P17, wzorzec zgody, moduły Android | własny adapter `ChatGateway` wg kontraktu; części Base44/ElevenLabs zastąpić własną implementacją | 5 |
| 2 | Omega-Atomic-Chat | `0137fb3` 29.12 | TS/TSX + Rust, ≥6322 pliki, ≥106 MiB | LICENSE jest, typ **niezweryfikowany**; third-party osobno | kompletny klient czatu z lokalnymi modelami — najbliższy warstwie czatu/inferencji | najpierw referencja projektowa + własny zamiennik Kotlin/Compose; kod dopiero po weryfikacji LICENSE | 5 |
| 3 | OMEGA-MCP-Server | `8340d6d` 26.12 | TypeScript, ~1,7 MB | brak (`private: true`) | warstwa narzędzi MCP dla czatu | `components/omega-mcp-server/` sidecar Node + klient MCP w Kotlinie | 5 |
| 4 | Knowledge-projects | `a4013c7` 29.12 | MD/Python/Rust, >1028 plików, 299 submodułów | brak w korzeniu; licencje upstream w środku | katalog modeli HF/GGUF, silniki inferencji, provenance/RAG | tylko selektywny wyciąg katalogu modeli; submoduły jako odnośniki | 4 |
| 5 | Projekt-ALETHEIA-AI- | `9f62616` 29.12 | Python, 72 pliki | brak | provenance/wiarygodność odpowiedzi: rekordy twierdzeń, ledger, Ed25519 | `components/aletheia/` + adapter rekordu dowodowego czatu | 4 |
| 6 | ocaf-runtime | `ae7d806` 23.12 | Rust, root 34 pozycje | brak pliku; `Cargo.toml` MIT; `vendor/` EPL-2.0 OR Apache-2.0 | walidator nagłówków GGUF, runtime agentowy | wybrane moduły (gguf_header) albo własna wersja; vendor z licencjami albo zależności crates.io | 4 |
| 7 | Omnitemporal-memory | `6b06e8a` 17.12 | Python, `src/` 78 plików | brak | pamięć czatu, mmap/matvec GGUF, cache KV | adapter + port wybranych modułów, nie hurtowo | 4 |
| 8 | Ai-game-factory | `8ea5bc7` 27.12 | TypeScript + Kotlin, 193 pliki | brak; `FLOOT-SOURCE-SNAPSHOT.md` do audytu | katalog MCP, traceability GF-001, zalążek Androida | selektywnie po audycie snapshotu FLOOT | 4 |
| 9 | Server | `89f45ac` 23.12 | Python, ~6 MB, atlas 63 moduły | brak; opcjonalny `universal-brain` Meta FAIR | backend/offload, inwentaryzacja modeli, llama.cpp na Termux | kopia wybranych części do `components/server/`; oryginał bez zmian; `universal-brain` nie włączać bez osobnej decyzji | 3 |
| 10 | Matematyka | `bcfc533` 29.12 | Python, 9 plików, ~53 KB | brak | walidacja katalogu MSC2020, audyt źródeł | `components/matematyka/` narzędzia Python | 3 |
| 11 | Art-Mat-Engine- | `333115c` 29.12 | Python + Lean, 46 plików | brak | algebra uniwersalna/logika, weryfikacja formalna | `components/art-mat-engine/` adapter Python; Lean jako dokumentacja | 3 |
| 12 | ai-game-builder | `0d47ad5` 27.12 | Python/C#, 63 submoduły silników | brak; submoduły = cudze licencje | kanoniczne provenance AetherForgeMCP | tylko moduł provenance/IR; submodułów silników nie włączać | 2 |
| 13 | Super-Brain- | `0130fd2` 28.12 | Python, 88 plików | brak; pochodzenie `packages/*.b64` i referencji nieustalone | narzędzia checkpointów/shardów wag | tylko dokumentacja/adapter; `.b64` i `references/` nie włączać bez audytu pochodzenia | 2 |
| 14 | Digital-Life | `37ab3f2` 27.12 | Python, ≥10318 plików, ≥348 MiB | brak w root; licencje podkomponentów | agregat integracji AI | wyłącznie selektywne wydobycie pojedynczych integracji po audycie licencji każdej | 2 |
| 15 | Sms-gateway | `a37d1e0` 29.12 | Python/FastAPI, 105 plików | brak; usługi zewnętrzne własne licencje | kanał SMS/głosowy | co najwyżej dokumentacja kontraktu API; backendu nie włączać | 2 |
| 16 | Problemy-milenijne | `fe71de9` 29.12 | Python + Lean, 901 plików | brak; `materiały źródłowe/` niezweryfikowane | taksonomia statusów twierdzeń | tylko dokumentacja; materiałów źródłowych nie kopiować | 1 |
| 17 | AI-New | `22e69e0` 29.12 | Lean, 94 pliki | brak; Mathlib Apache-2.0 upstream | formalizacja linear-attention | tylko dokumentacja/referencja | 1 |
| 18 | New-Math-Engine | `0c7ac00` 27.12 | Python/Lean/Coq, `src/` 505 plików | brak | korpus formalnej matematyki, adapter MCP | tylko dokumentacja/odnośnik; ewentualnie adapter MCP później | 1 |

## Zasady licencyjne

- Żadne z 18 repo nie ma zweryfikowanej licencji własnej w korzeniu
  (Omega-Atomic-Chat ma plik LICENSE o niezweryfikowanym typie;
  ocaf-runtime deklaruje MIT w `Cargo.toml` bez pliku). Kod Andrzeja
  traktujemy jako własny, ale **projekt Chat+ potrzebuje własnego pliku
  LICENSE** — propozycja: MIT dla kodu własnego Andrzeja, z osobnymi
  licencjami zachowanymi przy komponentach third-party. Decyzja: Andrzej.
- Cudzy kod bez zgodnej licencji (submoduły silników w ai-game-builder,
  kopie upstream w Knowledge-projects, `vendor/` w ocaf-runtime,
  scaffold Base44 w paulaai2, materiały źródłowe w Problemy-milenijne,
  dane/wagi o nieustalonym pochodzeniu w Super-Brain- i Digital-Life)
  **nie jest kopiowany**. Zastępuje go własna implementacja zgodna
  z projektem, opisana w `components/<nazwa>/PROVENANCE.md`.
- Sekrety: w inwentaryzacji nie znaleziono plików `.env`/kluczy/wag
  (tylko `.env.example` i nazwy zmiennych). Przy kopiowaniu wykluczać
  `.env*`, `*secret*`, klucze, keystore'y i katalogi typu `vps/secrets/`;
  w raportach tylko nazwy plików, nigdy wartości.

## Kolejność włączania (punkt po punkcie, zapisy na main)

1. Rejestr (ten plik) + procedura intake PDF/paczek. ← punkt 1
2. Warstwa czatu: własny `ChatGateway` wg kontraktu paulaai2 (P17, zgoda)
   + referencja projektowa Omega-Atomic-Chat; weryfikacja LICENSE Omegi.
3. OMEGA-MCP-Server jako sidecar + klient MCP w aplikacji.
4. ALETHEIA: rekord dowodowy odpowiedzi czatu.
5. Katalog modeli z Knowledge-projects jako dane rejestru modeli.
6. Omnitemporal-memory (pamięć) i ocaf-runtime (walidacja GGUF) — porty.
7. Server: kopia wybranych części (offload/inwentaryzacja modeli).
8. Ai-game-factory (katalog MCP/traceability) po audycie FLOOT.
9. Matematyka, Art-Mat-Engine- jako komponenty narzędzi Python.
10. ai-game-builder: moduł provenance AetherForgeMCP.
11. Pozostałe (Sms-gateway, Super-Brain-, Digital-Life, Problemy-milenijne,
    AI-New, New-Math-Engine): dokumentacja i selektywne wydobycie po
    audycie licencji/pochodzenia.

Każdy włączony komponent dostaje `components/<nazwa>/PROVENANCE.md`:
źródło (repo, HEAD, data), licencja, co skopiowano, co zastąpiono własną
wersją i dlaczego, testy.
