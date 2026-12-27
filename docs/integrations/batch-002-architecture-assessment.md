# Batch 002 — audyt i decyzje integracyjne nowych archiwów

## Zakres i integralność

Oceniono 10 archiwów dostarczonych w tej partii. Wszystkie 10 przeszło `ZipFile.testzip()` bez błędów CRC. Żaden APK, plik wykonywalny, skrypt instalacyjny, biblioteka natywna ani PoC nie został uruchomiony. Archiwa analizowano jako niezaufane dane wejściowe.

| Archiwum | Pliki | Rozmiar po rozpakowaniu | SHA-256 archiwum | Decyzja |
|---|---:|---:|---|---|
| Rozpakowane_APK.zip | 6 332 | 207 539 494 B | `f54c8ee8ff99ca0a1ded1395594549c6de24c1653470229263f2ee09c6bcfb1b` | Materiał do statycznej analizy APK, nie kod źródłowy Chat+. |
| Antigravity-Android-main.zip | 316 | 91 290 656 B | `1b2371043859807354aa1579aa92e3a9e0701c775a8329c3af13ae8a5b40c934` | Kandydat do analizy architektury agenta na Androidzie; brak rozpoznanego pliku LICENSE w archiwum, brak zgody na kopiowanie kodu. |
| Antigravity-main.zip | 221 | 6 891 436 B | `c81c5cf2030eae47071849b5e8675756efec0f75975eba1177951e649986bff7` | Osobna aplikacja Android, AGPL-3.0; nie scalać kodu z Chat+ bez świadomej decyzji copyleft i analizy komponentów. |
| antigravity-sdk-python-main.zip | 178 | 2 366 954 B | `262948b9d97f6614566cfd8ce7ffe763eed617542259a59461c19870b8ac4d90` | SDK Python, Apache-2.0; może być adapterem backendowym po instalacji oficjalnej dystrybucji runtime i audycie zależności. Nie jest runtime Android/ARM64. |
| antigravity-cli-main.zip | 15 | 3 801 176 B | `2e6d3559e57bace42f3d6b728cd8bf13bf2e95e0eccdb5de045f1f7ffdb05895` | CLI zewnętrzne, bez pliku LICENSE w archiwum; nie uruchamiać instalatora zdalnego typu curl-pipe-shell. Integracja wyłącznie przez jawny, odizolowany adapter po ustaleniu licencji i pochodzenia. |
| open-iov-master.zip | 1 931 | 92 000 909 B | `5e7c215efc5481d6f2ca448be0581dedcaa7083e9ff87a89903f514050524d82` | Projekt hypervisora/GMMU dla współdzielenia GPU NVIDIA w KVM, BSD-3-Clause z komponentami GPL/BSD; nie jest runtime dla Androida ani backendem GGUF. Pozostaje osobnym projektem infrastrukturalnym. |
| twilio-chatgpt-installable-plugin-v1.0.1.zip | 7 | 13 839 B | `2f69f6dabcaff75dab29be5d32539e5a3d215f46ddea1aac3256c6004ddb77fd` | Pakiet instrukcji/Agent Skill, nie serwer Twilio ani MCP. Nadaje się jako wzorzec manifestu; funkcje SMS wymagają rzeczywistego adaptera API i testów. |
| sms-man-virtual-numbers-main.zip | 8 | 322 915 B | `bd0ce9db18c40d62cf91cdee952cec9e3f7ff3061f39a363cc9c7be1a204e542` | Skrypt obciążeniowy aktywacji numerów, może generować płatne operacje i równoległe próby weryfikacji. Nie integrować pętli load-test/rotacji numerów. Dopuszczalny jest wyłącznie kontrolowany adapter providera dla legalnych, pojedynczych przepływów SMS po osobnej specyfikacji. |
| ion-intl-tel-input-master.zip | 61 | 657 356 B | `162dbbb137005190b104186f78db3155653f45af213c223984d8ecd592067aac` | Komponent Ionic 4 / Angular 8, MIT; zbyt stary i niekompatybilny bezpośrednio z Kotlin/Compose. Można wykorzystać wyłącznie koncepcję UX i walidacji E.164, implementując natywny komponent Chat+. |
| dcache-master.zip | 4 158 | 58 623 013 B | `f37aa98914484a1640cd9f1fb16022d39201db570ab53650c14018468b621ab0` | Rozproszony system storage, AGPL-3.0/LGPL/BSD; pełny serwer Java 21, nie biblioteka Android. Nie integrować kodu do aplikacji; ewentualny zewnętrzny storage connector przez protokół i osobną usługę. |

Łącznie: 10 archiwów, 13 226 plików, 463 507 768 bajtów deklarowanej zawartości rozpakowanej. Wartości są inwentarzem ZIP, nie liczbą plików przeznaczonych do importu do Chat+.

## Wnioski o spójnej integracji

Nie należy kopiować wszystkich projektów do jednego procesu ani monorepo bez granic. Chat+ ma być produktem nadrzędnym z kontraktami domenowymi. Integracje zewnętrzne działają jako adaptery, osobne procesy lub odizolowane aplikacje.

| Obszar | Docelowa integracja | Granica |
|---|---|---|
| Android agent / Antigravity | Agent Orchestrator + adapter sesji/terminala | Brak automatycznego roota; polecenia z listą uprawnień, workspace sandbox i potwierdzeniem działań. |
| Antigravity Python SDK | Opcjonalny backend provider/agent adapter | Tylko backend Python; runtime binarny i wymagania konta/API muszą być jawne. |
| Antigravity CLI | Opcjonalny adapter narzędzi desktopowych | Brak niekontrolowanego shell execution; licencja/pochodzenie do ustalenia. |
| Open-IOV | Zewnętrzny profil infrastruktury GPU | Nie jest sposobem uruchamiania GGUF na telefonie. |
| Twilio | SMS Provider Port | Jawne koszty, opt-in, idempotency key, limity, retry i redakcja PII. |
| SMS-MAN | Ewentualny pojedynczy provider adapter | Bez skryptu rotacji numerów, testów obciążeniowych i automatycznego omijania limitów. |
| Telefon input | Natywny Compose PhoneNumberField | E.164, walidacja regionu, oddzielenie numeru od kodu SMS; bez portowania Angular. |
| dCache | Zewnętrzny Object/Archive Storage adapter | Nie wbudowywać serwera AGPL do Androida. |

## GGUF i Hugging Face — aktualny stan repozytorium

README i `docs/models/gguf-huggingface.md` potwierdzają, że Chat+ ma już:
- wyszukiwanie/odczyt repozytorium Hugging Face przez Hub API;
- przypięcie wersji do pełnego commit SHA;
- filtrowanie plików GGUF i odczyt rozmiaru/metadata LFS;
- kolejkę WorkManager, HTTPS, wznawianie Range, retry i weryfikację rozmiaru/SHA-256, gdy Hub je udostępnia;
- token HF opcjonalnie szyfrowany przez Android Keystore;
- app-private storage i walidację ścieżek;
- ekran lokalnych modeli i walidowane ustawienia inferencji.

**Brakujący element jest jednoznaczny: wykonanie inferencji.** Aktualny manager pobiera i kataloguje modele, ale jeszcze ich nie uruchamia.

## Decyzja architektoniczna dla inferencji GGUF

1. Zachować istniejący model catalogue/downloader jako osobny moduł infrastruktury.
2. Dodać domenowy kontrakt `InferenceEngine` i implementację `LlamaCppEngine` przez JNI/NDK dla ABI `arm64-v8a`. Najpierw CPU baseline; Vulkan/GPU offload jako opcjonalny backend po testach urządzeniowych.
3. Nie wiązać domeny z konkretnym silnikiem: przyszły backend może implementować ten sam kontrakt.
4. Dodać import lokalnego GGUF przez Android Storage Access Framework. Kopiować do app-private storage, sprawdzić rozmiar, nagłówek/metadata, SHA-256 i wolne miejsce; nie wykonywać modelu z losowej ścieżki.
5. Oddzielić stany modelu: `NotInstalled`, `Downloading`, `Verifying`, `Ready`, `Loading`, `Running`, `Unloading`, `Failed`.
6. Ustawienia inferencji przechowywać per model: context, threads, batch, mmap, GPU layers, temperature, top-p i repeat penalty. Ograniczenia zależą od RAM/ABI/backendu, a nie od samego suwaka UI.
7. Ograniczyć pamięć: szacowanie KV cache, preflight wolnego RAM/storage, anulowanie ładowania, unload/release JNI i brak równoległego ładowania kilku dużych modeli domyślnie.
8. Testować na urządzeniach ARM64: model mały/średni, zimny/ciepły start, streaming tokenów, przerwanie, brak pamięci, uszkodzony GGUF, nieobsługiwana architektura/quantization, ekran wygaszony, proces ubity i wznowienie UI.
9. Rejestrować p50/p95/p99 TTFT i token/s, RAM peak, czas ładowania, energię/temperaturę oraz błędy; nie logować promptów, tokenów HF ani sekretów.

## Kolejność prac

- M-01: zachować obecny downloader HF i dodać testy integracyjne transferu/odtwarzania po błędach.
- M-02: kontrakt domenowy silnika inferencji + fake engine i testy stanów UI.
- M-03: zbudować llama.cpp dla Android NDK arm64-v8a, JNI i CPU smoke test.
- M-04: import lokalnego GGUF przez SAF i weryfikacja pliku.
- M-05: streaming tokenów, anulowanie, unload i kontrola pamięci.
- M-06: opcjonalny Vulkan backend i profilowanie konkretnego sprzętu.
- M-07: dopiero potem integracja agentów/Antigravity przez jawne adaptery narzędzi.

## Ryzyka i blokady

- Antigravity Android archive nie zawiera rozpoznanego pliku LICENSE. Nie kopiować kodu przed ustaleniem licencji i właściciela.
- Antigravity-main jest AGPL-3.0. Wymaga odrębnej decyzji licencyjnej; dokumentacja/protokół może być analizowany niezależnie od kopiowania implementacji.
- dCache jest serwerem Java 21 z AGPL/LGPL/BSD; jego pełna integracja z aplikacją Android byłaby architektonicznie i licencyjnie błędna.
- Open-IOV wymaga zgodnego hosta Linux/KVM/NVIDIA i nie udostępnia Androidowego backendu inferencji.
- Model GGUF jest niezaufanym wejściem dla natywnego parsera. Aktualizacje llama.cpp muszą być przypinane do konkretnego commita, budowane reproducibly i testowane na uszkodzonych plikach.
- Token HF i klucze providerów nie mogą trafiać do logów, plików modelu ani argumentów procesów.
- Sama zgodność rozmiaru pobranego pliku nie jest dowodem autentyczności; preferować Hub LFS SHA-256 i przypięty revision SHA.
- Import modeli wymaga kontroli licencji modelu i warunków repozytorium HF; aplikacja nie może sugerować, że każdy model jest dowolnie redystrybuowalny.

## Status

To jest audyt i decyzja architektoniczna. Nie oznacza importu obcych źródeł, uruchomienia ich binariów ani ukończenia lokalnej inferencji. Oryginalne archiwa pozostają niezmienione.
