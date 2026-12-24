# Integracje zewnętrznych narzędzi — audyt i decyzje

## Zakres

Oceniono osiem dostarczonych archiwów ZIP. Archiwa są materiałami źródłowymi do analizy; żaden skrypt, APK, biblioteka natywna, PoC ani instalator nie został uruchomiony. Oryginalne paczki pozostają niezmienione.

| Projekt | Zawartość | Licencja / ryzyko | Decyzja dla Chat+ |
|---|---|---|---|
| Awesome-AI-Hacking-Agents | Jednoplikowy katalog agentów i narzędzi, bez kodu aplikacji | Brak pliku licencji w archiwum; część pozycji automatyzuje brute force i exploitowanie | Nie kopiować tekstu ani nie uruchamiać narzędzi. Wykorzystać jako sygnał do niezależnego katalogu możliwości defensywnych; wymaga osobnego sprawdzenia licencji i aktualności każdego projektu. |
| OpenHack 2.1.1 | Lokalny skaner kodu, dashboard, provider adapters, pentest sandbox, CLI | AGPL-3.0-only; Bun >=1.3, Docker dla pentestów; telemetry install/update domyślnie włączona (możliwa dezaktywacja) | Integracja jako opcjonalny, odizolowany backend/adapter na desktopie lub serwerze. Nie scalać kodu AGPL z Android APK ani nie deklarować natywnego wsparcia Android. W pierwszej kolejności tylko skanowanie kodu i import wyników JSON; pentest wyłącznie po jawnej autoryzacji zakresu. |
| TermuxToNethunter | Stary instalator NetHunter | Apache-2.0; skrypt wymaga roota, wykonuje pm uninstall i rm -rf, pobiera APK przez HTTP, nie weryfikuje checksum ani podpisów i nie waliduje bezpiecznie ścieżek | Odrzucony do bezpośredniego użycia. Zastąpić nowym, nie-desktrukcyjnym kreatorem sprawdzającym środowisko i instalującym wyłącznie zweryfikowane artefakty HTTPS z podpisem/checksum. |
| rs-module | Binarny rs, biblioteka .so, listy ścieżek uwierzytelniania | Jawnie oznaczony jako proprietary; autor ostrzega o możliwej telemetrii; zawiera domyślne pary login/hasło do prób logowania; chmod 777, zapis do /lib | Zablokowany. Nie dołączać binariów ani list auth. Wymaga licencji, audytu binarnego, pochodzenia, SBOM i potwierdzenia braku telemetrii. |
| searchsploit-module | Krótki wrapper instalujący ExploitDB przez git clone | Brak licencji wrappera; brak pinowania rewizji, brak checksum, błędne sprzątanie (git clone zapisuje do bieżącego katalogu, a delete.sh usuwa /exploitdb) | Nie używać instalatora. Zaprojektować tylko lokalny, read-only indeks advisory/CVE i linkowanie do upstream; bez automatycznego uruchamiania exploitów. |
| StrykerOSS 6.5.1 | Android pentest suite, terminal, Debian chroot, QEMU/UML, root i USB | GPL-3.0 + licencje komponentów; app Gradle deklaruje target SDK 37 i ABI arm64, README podaje starsze dane (wersja 6.0 vs Gradle versionCode/versionName 651/6.5.1 oraz target SDK 28), szeroki zakres funkcji ofensywnych | Nie scalać aplikacji ani bibliotek GPL do Chat+ bez świadomej decyzji licencyjnej. Możliwa integracja jako osobna aplikacja towarzysząca przez jawny deep link/kontrakt, jeśli upstream zapewnia stabilny interfejs. Chat+ nie będzie żądał roota w tle. |
| CVE-2022-27255 | Firmware analysis, Ghidra scripts i PoC/exploit dla Realtek eCos | GPL-3.0; repo zawiera kod exploitujący i command injection | Dopuszczalny kierunek: defensywna analiza firmware offline i raport podatności. Nie integrować exploitów, injectorów, reboot PoC ani zdalnego wykonania poleceń. |
| Awesome GameDev Agent Skills | 82 skills + router, 12 silników, testy i narzędzia | Apache-2.0; walidator upstream przeszedł: 83 pliki SKILL.md, PASS | Najlepszy kandydat do bezpośredniego katalogu Agent Skills Chat+. Zachować autorstwo/licencję, przypiąć wersję źródła, zweryfikować skrypty i testy przed pakowaniem. |

## Zweryfikowany stan archiwów

- Wszystkie 8 archiwów przeszło test CRC ZIP.
- 2 542 wpisy łącznie (w tym katalogi), 1 987 plików regularnych.
- StrykerOSS zawiera ponad 100 MB danych rozpakowanych; nie kopiować go w całości do repozytorium Chat+.
- rs-module zawiera binaria o łącznym rozmiarze ponad 12 MB.
- CVE-2022-27255 zawiera nagranie PoC, slajdy i kod exploitujący; materiały te nie są składnikami aplikacji Chat+.

## Implemented in Chat+ repository

- `tools/external_archive_audit.py`: read-only ZIP audit; it rejects path traversal, ambiguous separators, duplicate case-folded names, symlinks, encrypted entries, unsupported special files, oversized members, excessive total expansion and suspicious compression ratios. It calculates SHA-256 and checks CRC without extracting or executing archive content.
- `tests/test_external_archive_audit.py`: 12 focused test cases for valid archives, path traversal, absolute and Windows paths, repeated separators, duplicate paths, symlinks, binary flagging, compression-ratio limits, corrupt and missing archives.
- `tools/security/finding_import.py`: bounded OpenHack report import contract. It validates finding fields, CWE/severity, source paths and line ranges; rejects malformed JSON, duplicate IDs and control characters; intentionally discards PoC scripts and never executes imported content.
- `tests/test_openhack_finding_import.py`: 9 focused test cases for schema validation, path safety, duplicate IDs, input bounds and PoC isolation.
- `docs/integrations/external-archive-inventory.json`: exact archive sizes, file counts and SHA-256 provenance for all eight uploaded ZIPs.
- `docs/integrations/gamedev-agent-skills.md`: complete skill-name catalog and Chat+ routing contract.

The source GameDev archive's upstream validator was run successfully: 83/83 SKILL.md files and repository wiring passed. The archive intake checks also passed for all eight real ZIPs. The newly committed Python unit-test files have been added to the repository's existing unittest discovery; a full repository test run has not yet been claimed.


OpenHack wymaga modelu AI dla skanowania; przesyła wybrane fragmenty kodu do skonfigurowanego providera. Historia i wyniki pozostają w lokalnym workspace. Zgodnie z README OpenHack wysyła też zdarzenia instalacji/aktualizacji, domyślnie włączone, z wersją, platformą i losowym identyfikatorem instalacji; można je wyłączyć przez ustawienie telemetry off lub OPENHACK_TELEMETRY=0. Integracja Chat+ powinna wymagać jawnego wyboru providera i pokazywać, które pliki/fragmenty opuszczają urządzenie.

## Granice integracji

### Android / urządzenie

Chat+ pozostaje aplikacją niezależną. Żaden z dostarczonych projektów nie uzasadnia automatycznego roota, instalowania pakietów, zmiany polityk systemowych ani wykonywania skryptów z archiwów. Integracja musi być jawna, ograniczona uprawnieniami i mieć stany Idle/Loading/Success/Empty/Error.

### Desktop / backend

OpenHack może być osobnym procesem skanującym. Kontrakt powinien przyjmować katalog projektu i ograniczony profil skanowania, a zwracać znormalizowane findings z dowodami, severity, confidence, CWE/CVE, lokalizacją, remediacją i hashami wejściowymi. Nie przekazywać mu kluczy Chat+ ani sekretów użytkownika. Nie uruchamiać pentestów bez osobnego potwierdzenia hostów, portów i okna testowego.

### Agent Skills

GameDev skills są instrukcjami i narzędziami deweloperskimi, a nie zaufanym kodem systemowym. Należy je uruchamiać wyłącznie na żądanie zadania, w ograniczonym workspace, z przeglądem komend i bez automatycznego instalowania zewnętrznych MCP/pluginów.

## Następne etapy implementacji

1. Dokończyć fizyczny import katalogu Agent Skills z routerem i 82 skillami, wraz z Apache-2.0, NOTICE, manifestem pochodzenia i testami.
2. Dodać bezpieczny, tylko-odczytowy kontrakt importu findings z OpenHack (walidator jest już w tools/security/finding_import.py); backend pozostaje osobnym procesem.
3. Dodać defensywny workflow analizy firmware: hash wejścia, izolowany ekstraktor, limity rozmiaru/czasu, statyczna analiza Ghidra i raport; bez exploitów.
4. Zastąpić stare instalatory Termux/NetHunter i SearchSploit bezpiecznymi, przypiętymi, weryfikowanymi instalatorami — dopiero po ustaleniu źródeł i licencji.
5. Odrzucić rs-module do czasu wyjaśnienia własności, telemetrii i pochodzenia binariów.
6. Rozważyć Stryker jako oddzielną aplikację towarzyszącą, nie jako moduł wbudowany w Chat+.

## Weryfikacja

tools/external_archive_audit.py wykonuje audyt ZIP bez ekstrakcji i bez wykonywania kodu. Sprawdza ścieżki, duplikaty, symlinki, szyfrowanie, limity rozmiaru, współczynnik kompresji, CRC i SHA-256. Pliki wykonywalne są tylko oznaczane do dalszej analizy.

Testy: python3 -m unittest discover -s tests -p 'test_external_archive_audit.py' -v oraz python3 -m unittest discover -s tests -p 'test_openhack_finding_import.py' -v.

## Korekta po przeglądzie plik-po-pliku (2026-12-24)

Poprzedni raport opisywał decyzje integracyjne, ale nie oznaczał indywidualnie każdego pliku jako ulepszonego. Nie należy traktować go jako zakończenia zadania. Aktualny, uczciwy rejestr postępu znajduje się w [per-file-work-log.md](per-file-work-log.md).

### Zmiany rzeczywiście wdrożone po ponownej analizie

- `tools/external_archive_inventory.py`: nowy audytor każdego wpisu ZIP, bez ekstrakcji; strumieniowe SHA-256, CRC, kontrola ścieżek, symlinków, typów specjalnych, szyfrowania, duplikatów po NFC/casefold, limitów rozmiaru i ratio kompresji; atomowy zapis raportu.
- `tests/test_external_archive_inventory.py`: testy nazw ścieżek, traversal, duplikatów, kolizji casefold, limitów i raportu.
- `integrations/termux-nethunter/main.sh`: bezpieczny przepływ verify/stage/install, hash i package ID, brak HTTP, brak uninstall i grant permissions, jawna zgoda.
- `integrations/searchsploit/install.sh` oraz `delete.sh`: instalacja wymaga oficjalnego origin i pełnego SHA commita; usuwanie ograniczone do własności Chat+.
- `integrations/router-scan/install.sh` i `delete.sh`: fail-closed, ponieważ dostarczony moduł jest proprietary i może zbierać telemetrię.
- Testy kontraktów instalatorów i rejestr decyzji per plik.

### Pliki nadal nieulepszone

Nie importowano jeszcze 1 296 plików StrykerOSS, 300 plików OpenHack ani 355 plików GameDev Skills. W tych projektach istnieją jedynie wcześniejsze fundamenty integracji i dokumentacja. Repozytorium CVE zawiera 21 plików wymagających odrębnego defensywnego przeglądu. Jednoplikowy katalog AI Hacking Agents wymaga sprawdzenia każdej referencji. Nie wolno przedstawiać tych zakresów jako ukończonych.

### Testy

Dodano testy jednostkowe dla audytora i testy kontraktowe instalatorów, w tym `bash -n` dla pięciu skryptów, jeżeli Bash jest dostępny. W tej sesji nie uruchomiono pełnego zestawu testów repozytorium ani emulatora Android; ich wynik pozostaje niepotwierdzony.
