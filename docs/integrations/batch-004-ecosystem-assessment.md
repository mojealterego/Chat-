# Batch 004 — ocena integracyjna ekosystemu Chat+

Data intake: 27 grudnia 2026 r.  
Repozytorium docelowe: `mojealterego/Chat-`, gałąź `main`.

## 1. Wynik inwentaryzacji

- 10 przesłanych archiwów, 10 unikalnych SHA-256; brak dokładnych duplikatów.
- 1 655 wpisów ZIP: 1 272 pliki regularne i 383 wpisy katalogów.
- 33 740 805 bajtów po rozpakowaniu; 18 686 216 bajtów archiwów.
- CRC: 10/10 PASS.
- Preflight strukturalny: zero ścieżek bezwzględnych/traversal, symlinków, wpisów szyfrowanych, plików specjalnych, kolizji NFC/casefold i archiwów o współczynniku kompresji przekraczającym 500:1.
- Nie rozpakowano artefaktów do systemu plików i nie uruchomiono żadnego skryptu, programu, binarium ani instalatora.

Pełny lokalny raport SHA-256 dla 1 272 plików regularnych został wygenerowany jako artefakt `batch-004-file-inventory.json`. To raport dołączony do bieżącej sesji, nie plik już zapisany w repozytorium. Status plików: 35 `REVIEWED_NO_CHANGE`, 6 `PRESERVED` (licencje/NOTICE), 10 `QUARANTINED`, 1 221 `PENDING`. Fingerprint nie oznacza, że zawartość pliku została w pełni przeanalizowana.

## 2. Rejestr archiwów

| Archiwum | Pliki | Rozmiar po rozpakowaniu | Licencja / status |
|---|---:|---:|---|
| mini-mobile-7-main.zip | 35 | 59 283 B | brak LICENSE; PENDING |
| mobile-mcp-main.zip | 82 | 1 822 711 B | Apache-2.0; PENDING |
| awesome-gamedev-agent-plugin-v1.1.0.zip | 344 | 2 444 157 B | Apache-2.0 + NOTICE; PENDING |
| awesome-gamedev-agent-plugin-v1.0.2.zip | 313 | 2 258 619 B | Apache-2.0 + NOTICE; REVIEWED_NO_CHANGE jako wersja porównawcza |
| Awesome-AI-Hacking-Agents-main.zip | 1 | 41 697 B | brak LICENSE; REVIEWED_NO_CHANGE |
| OpenHack-main.zip | 300 | 13 329 972 B | AGPL-3.0; PENDING |
| chatbot-main.zip | 183 | 1 183 787 B | Apache-2.0; PENDING |
| TermuxToNethunter-main.zip | 3 | 20 738 B | Apache-2.0; QUARANTINED |
| rs-module-main.zip | 8 | 12 579 545 B | proprietary/no license; QUARANTINED |
| searchsploit-module-main.zip | 3 | 296 B | brak LICENSE; QUARANTINED |

Wszystkie wartości są z odczytu przesłanych ZIP-ów. Pełne SHA-256 każdego archiwum i powody decyzji znajdują się w `source-archives/archive-manifest.json`.

## 3. Najważniejsze źródła dla przyszłej architektury

### 3.1 Mobile MCP — kandydat na adapter urządzeń

Źródło `mobile-next/mobile-mcp` to serwer MCP sterujący Androidem/iOS, emulatorami i symulatorami. Wskazane funkcje obejmują listę urządzeń, odczyt drzewa dostępności, tap/swipe/type, uruchamianie aplikacji, zrzuty ekranu, logi i nagrania. Projekt ostrzega, że agent uzyskuje możliwości urządzenia, dlatego zaleca odrębne urządzenie przeznaczone do automatyzacji.

**Decyzja:** zachować jako referencję do przyszłego `DeviceAutomationPort` / `MobileDeviceAdapter`, z wyborem konkretnego device ID dla każdej operacji, jawnym uprawnieniem użytkownika, listą dozwolonych akcji i dziennikiem audytowym. Nie łączyć automatyzacji z bezwarunkowym rootem ani nie wystawiać dowolnego polecenia powłoki jako narzędzia agenta. Zdalnej floty urządzeń nie alokować bez odrębnej zgody użytkownika i sprawdzenia kosztu.

**Ograniczenie platformy:** `manifest.json` deklaruje kompatybilność `darwin`; kod zawiera sterowanie Android przez ADB, ale to nie dowodzi, że serwer można uruchomić wewnątrz aplikacji Chat+ na Androidzie. W pierwszej kolejności wymagany będzie test hosta i adapter/most lokalny. Nie deklarować gotowej kontroli Samsunga, dopóki połączenie z rzeczywistym urządzeniem i testy uprawnień nie przejdą.

### 3.2 MINI-MOBILE-7 — odrębne laboratorium prywatnej sieci

Dokumentacja opisuje laboratorium LTE/5G dla maksymalnie siedmiu kontrolowanych urządzeń: Open5GS + MongoDB, UERANSIM do testów bez RF, Kamailio IMS i przyszły fizyczny RAN. Numery 7001–7007 są wewnętrznymi identyfikatorami, nie publicznymi polskimi numerami +48.

**Decyzja:** traktować jako niezależny projekt infrastrukturalny, nie jako moduł czatu ani sposób samodzielnego nadawania publicznych numerów. Etap software-only może być rozważany po uzyskaniu hosta Linux i testów; transmisja RF pozostaje zablokowana do weryfikacji wymagań UKE, sprzętu, USIM i uprawnień. Archiwum nie zawiera rozpoznanego LICENSE, więc nie kopiować jego kodu do Chat+ bez ustalenia praw do redystrybucji.

### 3.3 Awesome GameDev Agent — 1.1.0 jako aktualniejsza linia

Porównanie archiwów wykazało:
- v1.0.2: 120 plików `SKILL.md`, 313 plików regularnych;
- v1.1.0: 133 pliki `SKILL.md`, 344 pliki regularne;
- 313 wspólnych ścieżek, 8 plików wspólnych zmienionych, 31 nowych ścieżek, zero ścieżek wyłącznie w v1.0.2;
- README v1.1.0 deklaruje 24 role specjalistyczne oraz trzy szablony zespołów.

Nowa wersja zawiera opcjonalny lokalny MCP runtime w Pythonie, routing modeli, SQLite idempotency ledger, provider adapters i metryki p50/p95/p99. Dokumentacja rozróżnia katalog modeli od rzeczywistego prawa do inferencji; nowe trasy są domyślnie nieaktywne i wymagają weryfikacji.

**Decyzja:** v1.1.0 jest głównym materiałem referencyjnym; v1.0.2 zachować jako historię zmian. Nie kopiować 133 skills do aplikacji mobilnej jako jednego bloku. Wykorzystać dopiero wybrane kontrakty agentów, role, limity, handoff, idempotency, telemetrykę i reguły routingu w odrębnym module Agent Runtime. Dokumentacja mówi o zgodności z P17, nie o już wdrożonym połączeniu z kanonicznym P17; nie przedstawiać tego jako gotowej integracji. Testów runtime nie uruchamiano.

### 3.4 OpenHack — tylko izolowane, autoryzowane testy

Repozytorium zawiera skanowanie kodu i aktywny pentest aplikacji webowych. README silnika opisuje kontener nieuprzywilejowany, read-only filesystem, brak capabilities i host mounts, ograniczony egress przez proxy allowlist, limitowanie requestów, niezależny replay i wykonywanie PoC. Jednocześnie jest to narzędzie aktywnie badające i atakujące wskazany cel; sam checkbox autoryzacji jest tylko tak wiarygodny, jak dane wprowadzone przez operatora. Silnik deklaruje AGPL-3.0-only.

**Decyzja:** nie osadzać w zwykłym runtime użytkownika. Ewentualna przyszła integracja wyłącznie jako osobny, odizolowany runner dla środowisk własnych lub pisemnie autoryzowanych, z niezmiennym allowlist scope, limitami, zatwierdzeniem człowieka i osobnym przeglądem licencji AGPL. Bez uruchamiania PoC w obecnej fazie.

### 3.5 Chatbot — referencja web/UI, nie baza aplikacji

Archiwum to szablon Next.js App Router, React 19 i Vercel AI SDK 7, z Auth.js, Neon Postgres i Vercel Blob. Licencja Apache-2.0. Wartościowe są wzorce obsługi providerów, multimodalnego wejścia, historii i UI generatywnego.

**Decyzja:** nie scalać aplikacji Next.js z natywnym Chat+ Android/Jetpack Compose. Przenieść tylko zaakceptowane kontrakty i wzorce UI do odpowiednich warstw Kotlin, z zachowaniem offline-first i lokalnego przechowywania. Zależności Vercel/Neon nie stają się obowiązkową infrastrukturą Chat+.

## 4. Materiały wyłączone z produkcyjnego runtime

### TermuxToNethunter

Mimo licencji Apache-2.0 instalator pobiera APK i archiwa Kali przez HTTP, używa root, odinstalowuje i ponownie instaluje aplikacje, nadaje wiele uprawnień oraz wykonuje operacje `rm -rf` i zapisy do katalogów systemowych. Brak pinningu i weryfikacji pobranych artefaktów. **QUARANTINED — nie uruchamiać i nie importować.**

### Router Scan / rs-module

`info.md` deklaruje proprietary software i ostrzega, że autor nie gwarantuje braku telemetry/data collection. Pakiet zawiera binarium `rs`, bibliotekę `liblibrouter.so`, instalację z `chmod 777` do `/usr/bin` i `/lib`, a także pliki z parami login/hasło do paneli routerów. Brak licencji redystrybucyjnej i źródeł. **QUARANTINED — nie kopiować binariów ani list uwierzytelniających.**

### SearchSploit module

Instalator dodaje systemowy pakiet git i klonuje ExploitDB bez przypięcia commita; skrypt usuwający odinstalowuje git i usuwa `/exploitdb` bez weryfikacji własności katalogu. Brak licencji w archiwum. **QUARANTINED — nie używać instalatora.** Ewentualnie można rozważyć osobny, read-only katalog metadanych podatności z przypiętą rewizją, bez uruchamiania exploitów.

### Awesome AI Hacking Agents

Archiwum zawiera tylko jeden README-katalog repozytoriów, oznaczony jako WIP i przeznaczony do edukacyjnych/autoryzowanych testów. Nie zawiera implementacji agentów i nie ma rozpoznanego pliku LICENSE. **REVIEWED_NO_CHANGE — używać wyłącznie jako listy tropów do późniejszego, indywidualnego przeglądu źródeł.**

## 5. Granice bezpieczeństwa i decyzje integracyjne

1. Sterowanie urządzeniem wymaga device ID, user consent, ograniczonych akcji i audytu; brak niejawnego „current device”.
2. Root, NetHunter i narzędzia przechwytujące/atakujące nie są domyślnymi zdolnościami agenta Chat+.
3. Nie importować nieznanych binariów, list haseł, tokenów ani konfiguracji należących do cudzych projektów.
4. Aktywny pentest wymaga izolowanego runnera, niezmiennego scope i potwierdzonego uprawnienia.
5. Prawa do każdego kodu oceniać przed kopiowaniem; AGPL i brak LICENSE są osobnymi bramkami, Apache-2.0 nie znosi obowiązków NOTICE/attribution.
6. Zewnętrzne systemy sieciowe, RAN, host Linux, urządzenia fizyczne oraz dostęp do API są zależnościami; dokumentacja nie jest dowodem wdrożenia.

## 6. Status i prace pozostałe

Batch 004 jest zinwentaryzowany i opisany. Nie oznacza to ukończenia przeglądu 1 272 plików. 1 221 plików ma status PENDING, a archiwa z wyższym ryzykiem są odseparowane. Żaden moduł z tej partii nie został zainstalowany w Chat+ ani uruchomiony.

Następny porządek prac:
1. dokończyć per-file review i licencje dla Mobile MCP, MINI-MOBILE-7, GameDev Agent, OpenHack i Chatbot;
2. po zamknięciu intake utworzyć wspólną mapę ekosystemu i granic modułów;
3. dopiero potem realizować integracje sekwencyjnie, z testami kontraktowymi i symulacjami lokalnymi;
4. osobno przetestować most do fizycznego Samsunga i ewentualny lab 5G — bez deklarowania wdrożenia przed testem.

