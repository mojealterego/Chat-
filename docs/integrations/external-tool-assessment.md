# Integracje zewnętrznych narzędzi — audyt i decyzje

## Zakres

Oceniono osiem dostarczonych archiwów ZIP. Archiwa są materiałami źródłowymi do analizy; żaden skrypt, APK, biblioteka natywna, PoC ani instalator nie został uruchomiony. Oryginalne paczki pozostają niezmienione.

| Projekt | Zawartość | Licencja / ryzyko | Decyzja dla Chat+ |
|---|---|---|---|
| Awesome-AI-Hacking-Agents | Jednoplikowy katalog agentów i narzędzi, bez kodu aplikacji | Brak pliku licencji w archiwum; część pozycji automatyzuje brute force i exploitowanie | Nie kopiować tekstu ani nie uruchamiać narzędzi. Wykorzystać jako sygnał do niezależnego katalogu możliwości defensywnych; wymaga osobnego sprawdzenia licencji i aktualności każdego projektu. |
| OpenHack 2.1.1 | Lokalny skaner kodu, dashboard, provider adapters, pentest sandbox, CLI | AGPL-3.0-only; Bun >=1.3, Docker dla pentestów | Integracja jako opcjonalny, odizolowany backend/adapter na desktopie lub serwerze. Nie scalać kodu AGPL z Android APK ani nie deklarować natywnego wsparcia Android. W pierwszej kolejności tylko skanowanie kodu i import wyników JSON; pentest wyłącznie po jawnej autoryzacji zakresu. |
| TermuxToNethunter | Stary instalator NetHunter | Brak widocznej licencji; root, pm uninstall, rm -rf, pobieranie APK przez HTTP, brak checksum i walidacji wejścia | Odrzucony do bezpośredniego użycia. Zastąpić nowym, nie-desktrukcyjnym kreatorem sprawdzającym środowisko i instalującym wyłącznie zweryfikowane artefakty HTTPS z podpisem/checksum. |
| rs-module | Binarny rs, biblioteka .so, listy ścieżek uwierzytelniania | Jawnie oznaczony jako proprietary; autor ostrzega o możliwej telemetrii; chmod 777, zapis do /lib | Zablokowany. Nie dołączać binariów ani list auth. Wymaga licencji, audytu binarnego, pochodzenia, SBOM i potwierdzenia braku telemetrii. |
| searchsploit-module | Krótki wrapper instalujący ExploitDB przez git clone | Brak licencji wrappera; brak pinowania rewizji, brak checksum, błędne sprzątanie (apk del git nie usuwa repozytorium) | Nie używać instalatora. Zaprojektować tylko lokalny, read-only indeks advisory/CVE i linkowanie do upstream; bez automatycznego uruchamiania exploitów. |
| StrykerOSS 6.5.1 | Android pentest suite, terminal, Debian chroot, QEMU/UML, root i USB | GPL-3.0 + licencje komponentów; tylko arm64 w konfiguracji app; target SDK 37; szeroki zakres funkcji ofensywnych | Nie scalać aplikacji ani bibliotek GPL do Chat+ bez świadomej decyzji licencyjnej. Możliwa integracja jako osobna aplikacja towarzysząca przez jawny deep link/kontrakt, jeśli upstream zapewnia stabilny interfejs. Chat+ nie będzie żądał roota w tle. |
| CVE-2022-27255 | Firmware analysis, Ghidra scripts i PoC/exploit dla Realtek eCos | GPL-3.0; repo zawiera kod exploitujący i command injection | Dopuszczalny kierunek: defensywna analiza firmware offline i raport podatności. Nie integrować exploitów, injectorów, reboot PoC ani zdalnego wykonania poleceń. |
| Awesome GameDev Agent Skills | 82 skills + router, 12 silników, testy i narzędzia | Apache-2.0; walidator upstream przeszedł: 83 pliki SKILL.md, PASS | Najlepszy kandydat do bezpośredniego katalogu Agent Skills Chat+. Zachować autorstwo/licencję, przypiąć wersję źródła, zweryfikować skrypty i testy przed pakowaniem. |

## Zweryfikowany stan archiwów

- Wszystkie 8 archiwów przeszło test CRC ZIP.
- 2 296 wpisów łącznie, 2 296? — liczba wpisów obejmuje katalogi; liczba plików wynika z audytu każdego archiwum.
- StrykerOSS zawiera ponad 100 MB danych rozpakowanych; nie kopiować go w całości do repozytorium Chat+.
- rs-module zawiera binaria o łącznym rozmiarze ponad 12 MB.
- CVE-2022-27255 zawiera nagranie PoC, slajdy i kod exploitujący; materiały te nie są składnikami aplikacji Chat+.

## Granice integracji

### Android / urządzenie

Chat+ pozostaje aplikacją niezależną. Żaden z dostarczonych projektów nie uzasadnia automatycznego roota, instalowania pakietów, zmiany polityk systemowych ani wykonywania skryptów z archiwów. Integracja musi być jawna, ograniczona uprawnieniami i mieć stany Idle/Loading/Success/Empty/Error.

### Desktop / backend

OpenHack może być osobnym procesem skanującym. Kontrakt powinien przyjmować katalog projektu i ograniczony profil skanowania, a zwracać znormalizowane findings z dowodami, severity, confidence, CWE/CVE, lokalizacją, remediacją i hashami wejściowymi. Nie przekazywać mu kluczy Chat+ ani sekretów użytkownika. Nie uruchamiać pentestów bez osobnego potwierdzenia hostów, portów i okna testowego.

### Agent Skills

GameDev skills są instrukcjami i narzędziami deweloperskimi, a nie zaufanym kodem systemowym. Należy je uruchamiać wyłącznie na żądanie zadania, w ograniczonym workspace, z przeglądem komend i bez automatycznego instalowania zewnętrznych MCP/pluginów.

## Następne etapy implementacji

1. Dodać katalog Agent Skills z routerem i 82 skillami po walidacji, wraz z Apache-2.0 i manifestem pochodzenia.
2. Dodać bezpieczny, tylko-odczytowy kontrakt importu findings z OpenHack; backend pozostaje osobnym procesem.
3. Dodać defensywny workflow analizy firmware: hash wejścia, izolowany ekstraktor, limity rozmiaru/czasu, statyczna analiza Ghidra i raport; bez exploitów.
4. Zastąpić stare instalatory Termux/NetHunter i SearchSploit bezpiecznymi, przypiętymi, weryfikowanymi instalatorami — dopiero po ustaleniu źródeł i licencji.
5. Odrzucić rs-module do czasu wyjaśnienia własności, telemetrii i pochodzenia binariów.
6. Rozważyć Stryker jako oddzielną aplikację towarzyszącą, nie jako moduł wbudowany w Chat+.

## Weryfikacja

tools/external_archive_audit.py wykonuje audyt ZIP bez ekstrakcji i bez wykonywania kodu. Sprawdza ścieżki, duplikaty, symlinki, szyfrowanie, limity rozmiaru, współczynnik kompresji, CRC i SHA-256. Pliki wykonywalne są tylko oznaczane do dalszej analizy.

Testy: python -m unittest tests.test_external_archive_audit -v.
