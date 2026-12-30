# Intake: Ulepszenie Projektu Gemini-OpenAI Bridge

- Plik: `Ulepszenie Projektu Gemini-OpenAI Bridge.pdf`
- Data intake: 2026-12-30
- Rozmiar: 384597 B, 24 strony A4
- SHA-256: `779d4e46d84b878b1379cf467742733fa294cc649cbcae5f18f657f56ad78f47`
- Decyzja: **własny zamiennik / priorytet 4** (wzorce mostu chmurowego
  BYOK); produkt płatny jako domyślny: odrzucony
- PDF nie trafia na main; ten plik jest jego rozpiską.

## Treść / struktura

1. Raport modernizacji, hardeningu i optymalizacji kosztowej systemu
   `gemini-openai-bridge`: 34 pliki, ok. 92 KB, DDD + architektura
   heksagonalna (`src/domain`, `src/application`,
   `src/infrastructure`, `src/interfaces`), trzy kanały: serwer MCP,
   CLI, OpenAPI 3.1 dla Custom GPT Actions, Docker, testy.
   Zastrzeżenie dokumentu: dostępny był manifest plików, nie treść
   kodu — raport to plan i wzorce, nie audyt linia po linii.
2. Pipeline hybrydowy 3 etapów: (1) wyszukiwanie i dekompozycja
   (Gemini + Google Search Grounding), (2) głęboka synteza
   (model rozumujący OpenAI), (3) ekstrakcja strukturalna do JSON
   (lekki Gemini). Model kosztowy 1000 przebiegów/miesiąc.
3. Progi cenowe i technologiczne przełomu 2026/2027 wg dokumentu:
   wycofania modeli Gemini, podwojenie stawek 1.01.2027, płatny
   zapis cache 12.01.2027 (1,25×), limit Grounding 1500 RPD,
   FastMCP i OAuth 2.1 z PKCE + RFC 9728 dla konektora MCP ChatGPT.
4. Modernizacja adapterów: usunięcie parametrów próbkowania,
   `thinking_level` stały w sesji (ochrona cache KV), zamykanie
   klientów sync+async, OpenAI Responses API (`responses.parse`),
   `max_retries=0` + własny budżet czasu `asyncio.timeout`,
   Circuit Breaker i backoff z jitterem, obsługa refusal/incomplete,
   pliki >20 MB przez Files API z usuwaniem w `finally`.
5. Bezpieczeństwo: odczyt `sandbox_files/` przez `dir_fd` +
   `O_NOFOLLOW` + `fstat` (symlink/TOCTOU), kontener `read_only`,
   `cap_drop ALL`, non-root, wolumeny RO/RW, Cloudflare Tunnel
   + Access JWT, nagłówki proxy, limity OpenAPI (45 s, 100 tys.
   znaków), ToolAnnotations i schematy wyjściowe narzędzi MCP.
6. Plan wdrożenia P0/P1/P2 z kryteriami akceptacji i lista
   obowiązkowych testów regresyjnych; cytowane prace.

## Analiza krytyczna

- Nazwy modeli (gemini-4-hydrogen/carbon/argon, gpt-6.2-sol),
  ceny, daty i limity są **twierdzeniami dokumentu,
  niezweryfikowanymi niezależnie**. Żaden identyfikator modelu
  ani cena nie wchodzi do Chat+ bez sprawdzenia u źródła
  w dniu wdrożenia; katalog modeli chmurowych musi być
  konfigurowalny, nie zaszyty.
- Most zakłada płatne API jako rdzeń — sprzeczne ze startem 0 zł
  i lokalnym GGUF jako bazą Chat+. Koszt Groundingu wg samego
  dokumentu to ok. połowa kosztu przebiegu i twardy limit dzienny.
- Publiczna ekspozycja (tunel, OAuth, OpenAPI dla Custom GPT)
  to powierzchnia ataku niepotrzebna w aplikacji lokalnej;
  zdalny MCP tylko jako świadomy, opcjonalny tryb użytkownika.
- Wartościowe wzorce, zgodne z Chat+: adapter chmurowy BYOK za
  bramką kosztu, twardy budżet czasu i kosztu na przebieg,
  brak kaskadowych retry SDK, circuit breaker, walidacja
  strukturalnego wyjścia schematem, cache wyników wyszukiwania,
  limit fan-out, bezpieczny odczyt plików sandboxa, adnotacje
  narzędzi MCP, zamykanie klientów w lifespan.
- Klucze API: wyłącznie BYOK użytkownika, w Android Keystore /
  zmiennych środowiska backendu, nigdy w repo, logach ani APK.

## Decyzja

- **Do implementacji (własny kod, wzorzec):** opcjonalny moduł
  mostu chmurowego BYOK w chatcore — kontrakt adaptera dostawcy,
  budżet czasu/kosztu z `confirmOverUsd`, retry/circuit breaker,
  walidacja JSON Schema wyjścia, cache wyszukiwania, bezpieczny
  odczyt sandboxa; domyślnie wyłączony, lokalny GGUF zostaje bazą.
- **Referencja:** pipeline 3 etapów, OAuth 2.1/PKCE/RFC 9728,
  hardening Dockera i tunelu — tylko gdyby powstał tryb zdalny.
- **Odrzucone:** płatne API jako domyślny rdzeń, modele/ceny/daty
  z dokumentu bez weryfikacji, publiczna ekspozycja MCP/OpenAPI
  w MVP, Custom GPT Actions jako priorytet.
