# Chat+ — status konsolidacji

Stan na 2026-12-31, gałąź `main`. Jedna aplikacja Chat+:
czat lokalny, Game Builder, App Builder, foto, wideo, głos,
modele i integracja wszystkich wymienionych repozytoriów.
Koszt startu 0 zł, offline-first, licencje: nic nie kopiowane
bez zweryfikowanej licencji, copyleft tylko za zaporą IPC/MCP
albo własny zamiennik.

## Moduły nawigacji (Android)

Szkielet `gamebuilder/android/` ma nawigację 23 modułów:
Pulpit (pierwszy, ekran startowy), Czat, Agenci, Przeglądarka,
Workflow, Game Builder, App Builder, Foto, Wideo, Głos, Modele,
MCP, Chmura BYOK, Szukaj, Pamięć, Zadania, Notatki, Kalendarz,
Integracja 235, Prywatność, Ustawienia, Wydajność, Wydanie. Ekrany czatu, Game Buildera i App Buildera są
grywalne/interaktywne na mockach i placeholderach; foto, wideo,
głos, modele i integracja pokazują kontrakty i stan z rejestru.

## Game Builder — plan MVP 1–10

| Punkt | Zakres | Stan |
|---|---|---|
| 1 | JSON IR 1.0, walidator grafu, przykład, intake licencji | gotowe |
| 2 | Szkielet Android Kotlin/Compose, CI 16 KB | gotowe (build zweryfikowany; przebudowa czeka na pamięć środowiska) |
| 3 | Role agentów, pętla prompt→walidator→poprawka, adapter llama.cpp | gotowe (mock; JNI po intake wag) |
| 4 | GDD 16 sekcji, Kreator Gier, walidatory QD | gotowe |
| 5 | Eksporter JSON IR → Godot Tryb 0, Mind Map, Smart Assets | gotowe |
| 6 | Sandbox Preview grywalny, bramka Play AI policy | gotowe |
| 7 | Kartridż `.oxg`, bramka wydania, 5 szablonów | gotowe |
| 8 | Audio: normalizacja PL, kolejka dialogów, zgody głosowe, Oboe | gotowe (TTS po intake licencji) |
| 9 | Pionowy wycinek narracyjny „Mgła nad przystanią" | gotowe |
| 10 | Adaptery opcjonalne BYOL (Unity/UE, Cloud Forge, monetyzacja) | kontrakty gotowe |

## App Builder

JSON IR aplikacji 1.0, walidator (osiągalność ekranów, martwe
akcje, uprawnienia minimalne, AI policy), Kreator z 6
archetypami, eksporter Kotlin/Compose, paczka offline `.oxa`
z bramką wydania fail-closed. Testy 17/17.

## Integracja repozytoriów — fale

Pokrycie rejestru: 235/235 pozycji, żadna nie pominięta.

| Fala | Pozycje | Priorytet | Stan |
|---|---|---|---|
| 1 | 30 | 5 | gotowe |
| 2 | 79 | 4 | gotowe |
| 3 | 95 | 3 | gotowe |
| 4 | 31 | ≤2 | gotowe |

Moduły rejestru: agenci/pamięć 53, rdzeń czatu/LLM 33, MCP 31,
głos 27, ikony/dokumentacja 27, modele/RAG 26, foto 14,
App Builder 13, Game Builder 7, wideo 4.

Decyzje licencyjne: referencja projektowa 110, własny zamiennik
63, włączyć z atrybucją 37 (37/37 przypiętych wersją, `NOTICE`
kompletny), zapora copyleft 17, odrzucenia 7, CC-BY 1.

Rdzeń czatu włączany: szkielet JNI/NDK llama.cpp przypięty
`f7b4d5d`, `ModelEngine` w Kotlinie, ekran czatu lokalnego,
katalog modeli GGUF i menedżer pobierania z SHA-256 fail-closed.

## Testy

Pełny przebieg lokalny 2026-12-30 (wszystkie moduły naraz):
**234/234 OK** (224 + 10 nowych:
bramki wydania).

- Game Builder: 84/84 (walidator, agenci, GDD/Kreator/QD,
  eksport Godot, preview/policy, `.oxg`, audio, wycinek,
  adaptery, kontrakty JNI llama.cpp).
- App Builder: 17/17.
- Rdzeń czatu (`chatcore`): 133/133 (bramki wydania,
  wydajność i termika,
  dostępność i języki,
  bezpieczeństwo i dane,
  katalog/menedżer/czat,
  potoki foto/wideo/głosu,
  własny agent przeglądarki i silnik workflow,
  własny runtime agentów z limitami kroków/kosztu,
  confirmOverUsd i pamięcią sesji oraz orkiestracja ról
  Game/App Buildera na tym runtime,
  MCP/RAG/głos, foto/wideo/assety, przypinanie wersji i NOTICE,
  fale 4, konsolidacja dokumentacji z rejestrem).

Naprawiona regresja z tego przebiegu: testy przypinania wersji
oczekiwały stanu sprzed intake (27 przypiętych / 10 do intake);
po intake 2026-12-30 jest 37/37 przypiętych i 0 do intake,
bramka nie blokuje żadnej pozycji, NOTICE ma 37 wpisów —
testy zaktualizowane do tego stanu.

Przebudowa APK 2026-12-30: próby niskopamięciowe (Gradle 8.9
offline, lokalny mirror/cache, `-Xmx640m` i `-Xmx512m`, 1 worker,
bez daemona, Kotlin incremental off) — daemon Gradle pada przy
starcie ("first result from the daemon was empty") przy ok.
200–330 MB wolnej pamięci środowiska; APK z nawigacją modułów
nadal niezbudowany, bramka 16 KB na żywym APK nadal CZEKA.
Przygotowane, by build przeszedł przy większej pamięci: flagi
niskopamięciowe wpisane w `gamebuilder/android/gradle.properties`
(jvmargs 512m, workers=1, parallel off, incremental off), projekt
złożony lokalnie z najnowszym `MainActivity.kt` (1015 linii),
`ModelEngine.kt` i `AudioContract.kt`. Kolejna próba buildu
wymaga zgody Andrzeja (karta akceptacji wygasła 2026-12-30
wieczorem) i środowiska z pamięcią; podział `MainActivity.kt`
na pliki modułów rozważany dopiero, gdyby kompilator padał
na pamięci po starcie daemona — na razie pada daemon, nie
kompilator. Kod jest na main.

## Własne zamienniki — przeglądarka i workflow

- Agent przeglądarki własny (`chatcore/browser_agent.py`, zamiennik
  browser-use): kontrakt kroków goto/click/type/extract/submit/
  pay/send, limity kroków i kosztu, allowlista domen, zgoda
  człowieka przed akcją płatną/wysyłką (fail-closed), mock strony
  offline; prawdziwa przeglądarka po teście urządzenia.
- Silnik workflow własny (`chatcore/workflow.py`, zamiennik
  dify/Flowise): węzły task/condition, bezpieczne warunki bez
  eval, retry handlerów, dziennik przebiegu, limit kroków
  przeciw pętli w grafie.
- Ekrany Przeglądarka i Workflow w nawigacji Androida (kod;
  przebudowa APK jak wcześniej czeka na pamięć środowiska).

## Własne zamienniki — potoki foto/wideo/głosu

- Potok foto własny (`chatcore/photo_pipeline.py`): operacje
  niedestrukcyjne z walidacją zakresów, presety (portret,
  krajobraz, noc, czarno-białe, miniaturka), plan eksportu
  jpeg/png/webp/tiff bez GPS z sidecar JSON i hashem planu,
  kolejka wsadowa wiele źródeł × preset z deduplikacją.
  GIMP/darktable nadal wyłącznie za zaporą IPC/MCP.
- Potok wideo własny (`chatcore/video_pipeline.py`): oś czasu
  z dopisywaniem ripple, przycinaniem i usuwaniem z domknięciem
  luki, napisy SRT w obie strony z walidacją czytelności
  (≤21 zn/s, ≥0,8 s, bez nachodzenia), pakiet eksportu
  EDL + JSON + SRT fail-closed dla adaptera studia.
- Potok głosu własny (`chatcore/voice_pipeline.py`): kolejka
  STT/TTS z deduplikacją, normalizacja PL pod TTS, zgody głosowe
  fail-closed przed kolejkowaniem klonu, manifest wyników
  z SHA-256; mock offline kolejki plików WAV nie udaje
  rozpoznawania mowy (mowa na żywo: prawdziwe STT systemowe,
  sekcja na końcu).
- Ekrany Foto/Wideo/Głos w Androidzie rozwinięte z kart
  kontraktów do list operacji z wyborem grupy (kod;
  przebudowa APK jak wcześniej czeka na pamięć środowiska).

## Bezpieczeństwo i dane

- Sejf sekretów (`chatcore/privacy.py`): kontrakt `SecretVault`
  (na Androidzie Android Keystore, klucz AES-GCM, szyfrogram
  lokalnie); sekrety nigdy w repo, eksportach ani logach —
  eksport/import odrzuca klucze wyglądające na sekrety
  fail-closed, dziennik audytu sanityzuje szczegóły.
- Eksport/import danych użytkownika: JSON z SHA-256 treści,
  import weryfikuje format, wersję, kategorie i hash, zanim
  nadpisze dane. Kategorie: profil, czaty, projekty gry
  i aplikacji, ustawienia, pamięć.
- Usuwanie danych kategorii lub całości wymaga jawnego
  potwierdzenia `USUN` i jest audytowane.
- Dziennik audytu lokalny append-only z łańcuchem hashy
  (weryfikacja integralności całego dziennika).
- Kopia zapasowa projektów Game/App Buildera: manifest
  SHA-256 każdego projektu i całej paczki, odtwarzanie
  fail-closed po weryfikacji.
- Ekran Prywatność w nawigacji Androida (kod; przebudowa APK
  jak wcześniej czeka na pamięć środowiska).

## Dostępność i języki

- Katalog tekstów PL/EN (`chatcore/i18n.py`, 131 kluczy):
  etykiety 15 modułów, akcje, ekran Ustawienia, opisy `a11y.*`
  dla TalkBack i **wszystkie karty modułów** (`karta.*`).
  Cały interfejs Androida przełącza się PL/EN od razu; obiekt
  `Strings` w `MainActivity.kt` generowany z katalogu,
  zgodność 1:1 i brak twardych tekstów UI pilnowane testami
  `test_i18n_karty.py` (9/9). Luka „karty tylko po polsku"
  zamknięta; audyt naprawił też literówkę
  `A11yOutlinedA11yButton`.
- Ustawienia (`chatcore/settings.py` + ekran Ustawienia):
  język PL/EN, rozmiar tekstu 0,85–1,50 dokładany do skali
  systemowej, tryb ciemny systemowy/jasny/ciemny; model
  fail-closed, zgodny z kategorią „ustawienia" eksportu danych.
- Audyt dostępności (`chatcore/accessibility.py`,
  `docs/DOSTEPNOSC-I-JEZYK.md`): cele dotykowe ≥48 dp przez
  wrappery przycisków, `contentDescription` ze stanem wyboru,
  nagłówki semantyczne, kontrast tokenów jasnego i ciemnego
  motywu ≥4,5:1 (zmierzone 5,52–17,09:1). Audyt działa
  w testach na prawdziwym `MainActivity.kt`.

## Czeka na

1. Urządzenie: przebudowa APK z nawigacją modułów, test na
   telefonie, 16 KB, TalkBack.
2. Wagi: intake GGUF (SHA-256 per wariant, licencje Gemma /
   DeepSeek-R1 / Falcon-H1), build natywny llama.cpp JNI/NDK —
   dopiero wtedy prawdziwa inferencja; do tego czasu mock
   fail-closed, bez udawania odpowiedzi.
3. TTS i STT: prawdziwe silniki systemowe Androida wdrożone
   (2026-12-31, sekcje niżej); Kokoro/Chatterbox/whisper.cpp albo
   Piper jako proces zewnętrzny zostają opcjonalnymi silnikami
   offline/wyższej jakości po intake licencji i wag. Zgody
   głosowe egzekwowane; transkrypcja plików WAV w kolejce nadal
   mock offline.
4. LICENSE własnego kodu Chat+: Andrzej zdecydował
   2026-12-30 — kontynuować **bez LICENSE**; pliku LICENSE
   nie dodajemy, temat zamknięty do ewentualnej zmiany decyzji.

## Wydajność i termika

`chatcore/performance.py` (kod własny, stdlib): budżety modułów
(czas operacji lokalnej, pamięć robocza, rozmiar danych) —
czat 50 ms/64 MB, RAG 100 ms/128 MB, Game/App Builder
500 ms/256 MB, foto 1000 ms/384 MB, wideo 2000 ms/512 MB,
głos 300 ms/192 MB, modele 100 ms/1024 MB; budżet APK bez wag
150 MB. Strażnik termiczny kontrakt ADPF: statusy
PowerManager NONE–SHUTDOWN i thermal headroom; MODERATE
degraduje inferencję do 2 wątków, SEVERE pauzuje ciężką pracę,
CRITICAL zostawia lekkie UI, EMERGENCY/SHUTDOWN pauzują
wszystko, nieznany status = SEVERE (fail-safe). Benchmark
smoke operacji lokalnych chatcore (RAG, czat, integracja)
z pomiarem czasu i szczytu pamięci — w budżetach
(2026-12-30: RAG ok. 3,5 ms, czat ok. 0,4 ms). Ekran
Wydajność w Androidzie. Pomiary na urządzeniu (Perfetto,
ADPF headroom) czekają na telefon. Bez LICENSE.

## Lista wydania

`docs/WYDANIE.md` — 10 bramek przed publikacją: testy, 16 KB,
Play AI policy, NOTICE, prywatność, dostępność, wydajność,
urządzenie, wagi GGUF, NDK/llama.cpp. Skrypt
`chatcore/release_gate.py` sprawdza je lokalnie i raportuje
uczciwie OK / CZEKA / FAIL (2026-12-30: 6 przeszło, 4 czeka —
16 KB na APK, urządzenie, wagi, NDK — 0 fail; `--strict` daje
kod 2, dopóki cokolwiek czeka). Ekran Wydanie w nawigacji
Androida. Bez LICENSE.

## Intake wag Granite (przygotowanie)

`docs/INTAKE-WAG.md` — procedura pobrania GGUF Granite 4.0
Micro/Tiny z oficjalnego źródła IBM (organizacja ibm-granite na
Hugging Face wg intake paczki `granite-4.0`): licencja Apache-2.0
kodu i wag zweryfikowana w paczce, SHA-256/rozmiar/nazwa pliku do
wpisania wyłącznie ze źródła przy pobraniu (hashów i URL-i nie
wymyslamy), szacunki rozmiaru/RAM oznaczone jako szacunki, kroki
na urządzeniu przez menedżer modeli fail-closed. Katalog modeli
(`chatcore/catalog.py`) ma pola `intake` ze statusami
przygotowany → gotowy-do-pobrania → pobrany → zweryfikowany;
walidator pilnuje, że status gotowości wymaga źródła, pliku,
rozmiaru, SHA-256 i zweryfikowanej licencji, a modele warunkowe
nie przechodzą intake. Kandydaci jako pierwsi: Granite 4.0 Micro
i Tiny. Testy katalogu intake 8/8 OK (łącznie 242/242); po podpięciu
kart pod katalog PL/EN łącznie 251/251.
Wag w repo nie ma; APK nadal czeka na pamięć środowiska, buildu
nie forsujemy. Bez LICENSE.

## Podział MainActivity.kt na pliki modułów

`MainActivity.kt` (1172 linie) podzielony na pliki tego samego
pakietu: `MainActivity.kt` (aktywność, nawigacja, Ustawienia),
`Strings.kt` (katalog PL/EN generowany z `chatcore/i18n.py`),
`UiCommon.kt` (wrappery dostępności, karty wspólne),
`ModuleCards.kt`, `GameBuilderCards.kt`, `AgentCards.kt`,
`AppChatCards.kt`. Symbole między plikami jako `internal`,
importy przycięte per plik. Audyt statyczny
`chatcore/tests/test_podzial_android.py`: ten sam pakiet, brak
duplikatów deklaracji, każdy import użyty, surowe Button tylko
w wrapperach, MainActivity < 300 linii. Testy i18n i konsolidacji
czytają wszystkie pliki `.kt` pakietu. Przygotowanie pod build;
APK nadal czeka na pamięć środowiska, buildu nie forsujemy.
Bez LICENSE.
Audyt podziału 7/7 OK; łącznie testy 258/258 (251 + 7 nowych).

## Trwały DataStore ustawień i sesji czatu

`PersistentStore.kt` (pakiet Androida): kontrakt `SettingsStore`
i `ChatSessionStore` oraz implementacja
`DataStorePersistentStore` na DataStore Preferences (jeden magazyn
`chatplus`, zależność `androidx.datastore:datastore-preferences:1.1.1`).
Ustawienia zgodne z `chatcore/settings.py` (język pl/en, skala
tekstu 0,85–1,50, tryb system/light/dark), wartości spoza zakresu
przy odczycie wracają do domyślnych, błąd odczytu IO daje puste
preferencje zamiast awarii. Historia czatu trwała (limit 200
wiadomości, kodek z ucieczką separatorów, role tylko
user/assistant, czyszczenie sesji w kontrakcie); sekrety nigdy
nie trafiają do tego magazynu (sejf Keystore osobno). UI:
Ustawienia i karta czatu podpięte pod Flow magazynu, zapis przez
`store.update`/`store.append`. Audyt statyczny
`chatcore/tests/test_datastore_android.py` 9/9 OK; łącznie testy
267/267 (258 + 9 nowych). APK bez forsowania — kompilacja
i test na urządzeniu czekają na pamięć środowiska. Bez LICENSE.

## Trwałe projekty Game/App Buildera

`ProjectStore.kt` (Android): magazyn plików JSON IR w
`filesDir/projects/<game|app>/<id>.json`, zapis atomowy
(tmp + rename), lista z metadanymi i SHA-256, wczytywanie
fail-closed (ir_version 1.0, project.title, brak sekretów),
limity 100 projektów i 2 MB, usuwanie tylko z potwierdzeniem.
`ProjectsCard.kt`: zapis bieżącego projektu, lista, wczytywanie
i usuwanie z dialogiem potwierdzenia (teksty `karta.projekty.*`
PL/EN); podpięte w Game Builderze (wczytany projekt zastępuje
podgląd) i App Builderze (archetyp). Odpowiednik logiki:
`chatcore/project_store.py`. Testy: logika 8/8
(`test_project_store.py`) i audyt statyczny Androida 7/7
(`test_projekty_android.py`); łącznie 282/282 (267 + 15 nowych).
APK bez forsowania — kompilacja i test na urządzeniu czekają na
pamięć środowiska. Bez LICENSE.

## Import/eksport paczek .oxg/.oxa (SAF)

`PackageIo.kt` (Android): kontrakt plikow Storage Access
Framework — eksport przez `CreateDocument`, import przez
`OpenDocument`, bez uprawnien do plikow; uzytkownik wybiera
miejsce. Paczka to ZIP z manifestem (`oxg-manifest.json` /
`oxa-manifest.json`) z SHA-256 kazdego pliku. Import fail-closed:
weryfikacja manifestu i hashy PRZED zapisem do ProjectStore
(path traversal, duplikaty, pliki spoza manifestu, limity
50 MB / 500 plikow odrzucaja cala paczke, nic nie zapisuje).
Pelne paczki wydania (`gamebuilder/oxg.py`,
`appbuilder/package.py`) przechodza import; eksport z aplikacji
jest minimalny (JSON IR + manifest, deterministyczny).
Przyciski Eksportuj/Importuj paczke w `ProjectsCard.kt`
(teksty `karta.projekty.eksportuj/importuj/...` PL/EN).
Odpowiednik logiki: `chatcore/package_io.py`. Testy: logika
i audyt statyczny SAF 9/9 (`test_package_io.py`); lacznie
291/291 (282 + 9 nowych). APK bez forsowania — kompilacja
i test SAF na urzadzeniu czekaja na pamiec srodowiska.
Bez LICENSE.

## Menedzer modeli w Androidzie

`ModelManager.kt` (Android): katalog 10 modeli GGUF jako lustro
`chatcore/catalog.py` (licencja, status intake, szacunki rozmiaru
i RAM Granite), blokada pobrania fail-closed (`downloadBlockerKey`:
model warunkowy / niezweryfikowana licencja / niekompletny intake /
brak SHA-256), pliki w `filesDir/models/<id>.gguf(.part)`, stan
brak/czesciowy/gotowy/niezweryfikowany, kontrakt pobierania
wznawialnego (`ResumableDownloader`: naglowek Range od rozmiaru
.part, dopisywanie append, anulowanie zachowuje .part, weryfikacja
SHA-256 i atomowa promocja po pobraniu). Token Hugging Face:
`KeystoreTokenStore` — klucz AES/GCM w Android Keystore (alias
`chatplus_hf_token`), na dysku tylko szyfrogram `hf_token.enc`,
token nigdy w repo ani logach. `ModelsCard.kt`: lista katalogu ze
statusem intake i stanem na urzadzeniu, przycisk pobrania aktywny
tylko bez blokady, teksty `karta.modele.*` PL/EN. Wag nie pobrano:
wszystkie modele zablokowane do intake (docs/INTAKE-WAG.md).
Odpowiednik logiki: `chatcore/manager.py` (`download_blocker`,
`DownloadSession`, `InMemoryTokenStore`). Testy: logika i audyt
statyczny Androida 12/12 (`test_model_manager.py`); lacznie
303/303 (291 + 12 nowych). APK bez forsowania — kompilacja i test
na urzadzeniu czekaja na pamiec srodowiska. Bez LICENSE.

## MCP w Androidzie

`McpClient.kt` (Android): klient JSON-RPC 2.0 (initialize /
tools/list / tools/call) z transportem wstrzykiwanym (stdio/HTTP
na urzadzeniu, `MockMcpTransport` offline), klasyfikacja ryzyka
narzedzia (`McpToolRisk`: lokalne / wysylka / platne wg adnotacji
MCP i slow kluczowych) i bramka zgody czlowieka fail-closed —
narzedzie platne/wysylkowe bez `confirm` nie wychodzi z klienta
(blad -32001). Rejestr `MCP_SERVER_REGISTRY`: 31 pozycji modulu
MCP z mapy integracji 235 (nr, repo, fala, prio, licencja, status;
zrodlo docs/integracja-wszystkich.json, nic nie kopiowano).
`McpCard.kt`: lista serwerow wg fal, mock z narzedziami kazdej
klasy ryzyka, przelacznik zgody, teksty `karta.mcp.*` PL/EN;
modul MCP w nawigacji obok Modeli. Odpowiednik logiki:
`chatcore/mcp.py` (`SERVER_REGISTRY`, `classify_tool`,
`requires_consent`, `mock_chatplus_server`, `confirm` w
`McpClient`). Testy: logika i audyt statyczny Androida 10/10
(`test_mcp_android.py`); lacznie 313/313 (303 + 10 nowych).
APK bez forsowania — kompilacja i transport na urzadzeniu
czekaja na pamiec srodowiska. Bez LICENSE.

## Wdrozenie decyzji ze scalenia PDF (Silnik AI 2027 / Bridge)

`chatcore/transactions.py`: dziennik transakcji JSON IR Game/App
(migawki, undo/redo, hash stanu SHA-256 kanonicznego JSON,
lancuch hashy wpisow, eksport/import z weryfikacja).
`chatcore/project_query.py`: kompaktowe zapytania projektu dla LLM
(selekcja kolekcji scen/ekranow/wezlow/assetow po typie/id/tresci,
projekcja pol, limit, selektor tekstowy, podsumowanie) zamiast
calego dokumentu. `chatcore/cloud_adapter.py`: opcjonalny adapter
chmurowy BYOK domyslnie wylaczony (klucz tylko resolver
Keystore/env, confirmOverUsd, budzet sesji, circuit breaker,
retry, cache, walidacja wyjscia, mock offline). Testy 9/9
(`test_pdf_wdrozenie.py`); lacznie 322/322 (313 + 9 nowych).
Bez LICENSE, kod z PDF-ow nie kopiowany.

## Undo/redo UI i ekran adaptera BYOK

`JournalCloudCards.kt`: `ProjectJournalState` (migawki JSON IR,
undo/redo, hash stanu SHA-256, lancuch hashy wpisow; odpowiednik
`chatcore/transactions.py`) i `UndoRedoBar` podpiete w Game
Builderze (wczytanie projektu = wpis `load`, cofniecie przywraca
JSON IR i tytul) oraz App Builderze (zmiana archetypu i wczytanie
= wpisy dziennika). Ekran `CloudByokCard` w module Chmura BYOK:
domyslnie off, klucz tylko status Keystore, bramka kosztu
`confirmOverUsd` 0,10 USD i budzetu sesji 1,00 USD fail-closed,
test mock offline niczego nie wysyla (odpowiednik
`chatcore/cloud_adapter.py`). Teksty `karta.undo.*`,
`karta.chmura.*`, `modul.chmura` PL/EN. Testy statyczne/logiki
8/8 (`test_undo_byok_ui.py`); lacznie 330/330 (322 + 8 nowych).
APK bez forsowania. Bez LICENSE.

## Wyszukiwanie w projektach i czacie

`chatcore/search_index.py`: indeks odwrocony w pamieci z projektow
JSON IR Game/App Buildera i historii czatu, normalizacja PL bez
znakow diakrytycznych, dopasowanie prefiksowe AND, ranking TF
z premia za tytul, zapytania kompaktowe (filtr zrodla game/app/chat,
limit, projekcja pol, snippet), usuwanie/aktualizacja dokumentow,
hash stanu; sekrety i role system nie wchodza do indeksu. Ekran
Szukaj w Androidzie (`SearchCard.kt`, modul `modul.szukaj`):
indeks z `FileProjectStore` i historii czatu, pole zapytania,
wybor zrodla, wyniki z wynikiem i snippetem, teksty
`karta.szukaj.*` PL/EN. Testy logiki i audytu statycznego 9/9
(`test_szukaj.py`); lacznie 339/339 (330 + 9 nowych).
APK bez forsowania. Bez LICENSE.

## Pamiec dlugoterminowa czatu

`chatcore/long_term_memory.py`: fakty trwale tylko za jawna zgoda
uzytkownika (dodanie `consent=True` albo zatwierdzenie propozycji
modelu z kolejki `pending`; propozycje nie wchodza do kontekstu
przed zatwierdzeniem), przeglad/edycja/przypinanie/usuwanie
(usuwanie i czyszczenie wymagaja potwierdzenia `USUN`), sekrety
odrzucane fail-closed, eksport/import z walidacja i hash stanu.
Wstrzykiwanie do kontekstu: przypiete najpierw, potem trafnosc do
zapytania, twardy limit tokenow (domyslnie 512, szacunek
~4 znaki/token) z raportem pominiec. Ekran Pamiec w Androidzie
(`MemoryCard.kt`, modul `modul.pamiec`): nowy fakt z przelacznikiem
zgody, lista faktow z edycja i usuwaniem, propozycje do
zatwierdzenia/odrzucenia, podglad kontekstu w limicie tokenow;
zapis DataStore (`MemoryStore` w `PersistentStore.kt`, klucze
`memory_facts`/`memory_pending`), teksty `karta.pamiec.*` PL/EN
(katalog 238/238). Testy logiki i audytu statycznego 9/9
(`test_pamiec.py`); lacznie 348/348 (339 + 9 nowych).
APK bez forsowania. Bez LICENSE.

## Zadania i przypomnienia lokalne

`chatcore/tasks.py`: lista zadan offline (terminy ISO, data bez
godziny = 9:00, priorytety low/normal/high, powtarzalnosc
dzienna/tygodniowa/miesieczna z nastepnym wystapieniem po
ukonczeniu, grupy zalegle/dzis/nadchodzace/bez terminu/zrobione,
usuwanie za potwierdzeniem `USUN`, sekrety odrzucane,
eksport/import i hash stanu). Plan powiadomien: przypomnienie
domyslnie 60 minut przed terminem, zalegle jako natychmiastowe;
kontrakt Androida: kanal `chatplus_tasks`, uprawnienie
POST_NOTIFICATIONS, harmonogram WorkManager, dokladne alarmy
tylko za zgoda SCHEDULE_EXACT_ALARM. Ekran Zadania w Androidzie
(`TasksCard.kt`, modul `modul.zadania`): dodawanie z terminem
jutro/tydzien/bez terminu i priorytetem, ukonczenie/cofniecie/
usuwanie, oznaczenia ZALEGLE/DZIS; zapis DataStore (`TaskStore`
w `PersistentStore.kt`, klucz `tasks_local`), teksty
`karta.zadania.*` PL/EN (katalog 258/258). Testy logiki i
audytu statycznego 9/9 (`test_zadania.py`); lacznie 357/357
(348 + 9 nowych). APK bez forsowania. Bez LICENSE.

## Notatki lokalne z tagami i wyszukiwaniem

`chatcore/notes.py`: notatki offline (tytul, tresc, tagi
znormalizowane bez # i znakow diakrytycznych, unikalne, limit
20; przypinanie, edycja, usuwanie za potwierdzeniem `USUN`,
sekrety odrzucane, eksport/import i hash stanu). Wyszukiwanie
prefiksowe AND bez diakrytykow po tytule, tagach i tresci
(ranking tytul > tag > tresc, przypiete najpierw), filtr tagu,
lista tagow z licznikami. Ekran Notatki w Androidzie
(`NotesCard.kt`, modul `modul.notatki`): dodawanie z tagami po
przecinku, pole wyszukiwania, przypinanie/odepinanie/usuwanie;
zapis DataStore (`NoteStore` w `PersistentStore.kt`, klucz
`notes_local`), teksty `karta.notatki.*` PL/EN (katalog
274/274). Testy logiki i audytu statycznego 9/9
(`test_notatki.py`); lacznie 366/366 (357 + 9 nowych).
APK bez forsowania. Bez LICENSE.

## Kalendarz lokalny

`chatcore/calendar_local.py`: wydarzenia offline (poczatek/koniec
ISO, domyslnie 1 h, calodniowe, miejsce, powtarzalnosc
dzienna/tygodniowa/miesieczna/roczna z `until` albo `count`,
rozwijanie wystapien w zakresie z limitem 500, miesieczna
przycina dzien do konca miesiaca), wykrywanie konfliktow
(nakladanie wystapien roznych wydarzen; stykajace sie to nie
konflikt), wolne okna dnia 8:00-20:00, usuwanie za
potwierdzeniem `USUN`, sekrety odrzucane, eksport/import i hash
stanu. Ekran Kalendarz w Androidzie (`CalendarCard.kt`, modul
`modul.kalendarz`): dodawanie dzis/jutro/za tydzien 9:00-10:00,
powtarzanie i calodniowe przelaczane, oznaczenia DZIS/KONFLIKT
(konflikty na wystapieniach 30 dni), usuwanie; zapis DataStore
(`EventStore` w `PersistentStore.kt`, klucz `calendar_local`),
teksty `karta.kalendarz.*` PL/EN (katalog 292/292). Testy logiki
i audytu statycznego 9/9 (`test_kalendarz.py`); lacznie 375/375
(366 + 9 nowych). APK bez forsowania. Bez LICENSE.

## Pulpit dnia

`chatcore/dashboard.py`: agregacja tylko do odczytu zadan
(grupy zalegle/dzis/nadchodzace/bez terminu/zrobione),
kalendarza (dzis/jutro, konflikty, wolne okna), notatek
(przypiete, ostatnie, tagi), projektow Game/App Buildera
(liczniki i listy) i statusu bramek wydania (domyslnie
6 przeszlo / 4 czeka / 0 fail z docs/WYDANIE.md, nadpisywalne
wynikiem release_gate); lista uwagi: zalegle zadania, konflikty
wydarzen, zadania high na dzis, bramki failed; sekrety w
tytulach maskowane, hash stanu bez czasu generacji. Ekran
Pulpit w Androidzie (`DashboardCard.kt`, modul `modul.pulpit`)
jako pierwszy modul nawigacji i ekran startowy: liczniki z
DataStore (zadania/notatki/wydarzenia) i FileProjectStore
(projekty), bramki 6/10; teksty `karta.pulpit.*` PL/EN
(katalog 303/303). Testy logiki i audytu statycznego 9/9
(`test_pulpit.py`); lacznie 384/384 (375 + 9 nowych).
APK bez forsowania. Bez LICENSE.

## Audyt repo (2026-12-31)

Pełny audyt statyczny i spójności: [AUDYT-REPO.md](AUDYT-REPO.md).
Wynik: 656 plików, testy modułów 384/384 (chatcore 283, Game
Builder 84, App Builder 17; osobny zestaw `tests/` 287 definicji),
rejestr 235/235, NOTICE 37 pozycji, katalog PL/EN 303/303,
brak pliku LICENSE (decyzja Andrzeja), brak plików sekretów.
Naprawione w audycie: lista modułów w README i STATUS (23).
APK bez forsowania. Bez LICENSE.


## Production Agents — Cinema Studio i Game Builder

Dodano `chatcore/production_agents.py` oraz testy kontraktu.
Katalog obejmuje 17 ról Cinema Studio i 17 ról Game Buildera. Orchestrator
blokuje zadania bez zależności, wymaga artefaktu przed akceptacją, egzekwuje
bramki człowieka i limity: klip video maksymalnie 30 sekund, film maksymalnie
7200 sekund.

Status tego etapu: **PASS-SIM — 9/9 testów lokalnych**.
Rzeczywiste generowanie mediów, render, inferencja, Android, GPU i HIL:
**NOT_RUN**.

## Prawdziwy TTS systemowy (2026-12-31)

Moduł Głos ma prawdziwą syntezę mowy zamiast samego mocka:
`SystemTts.kt` na `android.speech.tts.TextToSpeech` (offline,
bez wag, bez intake licencji, koszt 0 zł) — inicjalizacja,
język PL/EN zgodny z ustawieniami, kolejka wypowiedzi
QUEUE_ADD/QUEUE_FLUSH z dzieleniem na fragmenty ≤180 znaków,
stop i shutdown przy opuszczeniu ekranu, uczciwe stany braku
silnika / braku danych językowych / języka nieobsługiwanego /
błędu (nic nie jest udawane ani po cichu zamieniane na inny
język). Karta `VoiceCard.kt` w module Głos: pole tekstu,
Powiedz/Stop, linia stanu; teksty `karta.glos.tts.*` PL/EN
(katalog 317/317). Klon głosu nadal tylko z aktywną zgodą
fail-closed; głos systemowy zgody nie wymaga. Logika stanów i
kolejki jako wykonywalny model `chatcore/tts_system.py`.
Testy nowe 16/16 (`test_tts_system.py`: logika + audyt
statyczny Androida). W tym samym punkcie naprawiono 5 porażek
sprzed TTS (deklarowane wcześniej 384/384 nie odtwarzało się
na HEAD 8389a97): test sekretów DataStore dopuszcza wyłącznie
obronny wzorzec odrzucający sekrety (żaden prawdziwy sekret
w magazynie), liczba modułów w teście i18n 23 zgodnie ze
stanem repo, klucze ryzyka MCP jawne w `McpCard.kt` zamiast
składania dynamicznego oraz dopisany brakujący przycisk
Przypnij/Odepnij faktów pamięci (`setFactPinned`), symbole
między plikami jako `internal` w `ModelEngine.kt`, test
natywny zaktualizowany do `ChatCard(language, ...)` i silników
w `AppChatCards.kt`. Pełny przebieg po naprawie (unittest):
chatcore 308/308, Game Builder 84/84, App Builder 17/17,
łącznie 409/409. Kompilacja Kotlin i
zachowanie na telefonie nadal czekają na przebudowę APK
(pamięć środowiska) i test na urządzeniu — bramki wydania bez
zmian (6 przeszło / 4 czeka / 0 fail wg docs/WYDANIE.md).
STT domknięte tego samego dnia sekcją poniżej. Bez LICENSE.

## Prawdziwe STT systemowe (2026-12-31)

Moduł Głos ma prawdziwe rozpoznawanie mowy na żywo zamiast samego
mocka/kontraktu: `SystemStt.kt` na
`android.speech.SpeechRecognizer` (bez wag, bez intake licencji,
koszt 0 zł) — język PL/EN zgodny z ustawieniami (`pl-PL`/`en-US`,
zmiana języka w trakcie sesji ją anuluje), wyniki częściowe na
żywo i końcowe do edytowalnego pola, Stop (`stopListening`, wynik
końcowy jeszcze wraca) i Anuluj (`cancel`, bez wyniku), `destroy`
przy opuszczeniu ekranu. Uczciwe stany: brak usługi rozpoznawania,
brak uprawnienia mikrofonu, błąd sieci, brak dopasowania, język
nieobsługiwany, błąd usługi — nic nie jest udawane. Uprawnienie
`RECORD_AUDIO` (jedyne w manifeście aplikacji, do tego `<queries>`
widoczności usługi `RecognitionService`) prosimy wyłącznie po
kliknięciu Słuchaj, nigdy przy wejściu na ekran. Audio nie jest
nagrywane ani zapisywane przez aplikację (bufor usługi celowo
ignorowany); to, czy usługa systemowa przetwarza mowę lokalnie czy
sieciowo, zależy od urządzenia i jest powiedziane wprost w karcie.
Karta STT w `VoiceCard.kt`: Słuchaj/Stop/Anuluj przez wrappery
dostępności, nagłówek semantyczny, linia stanu i wynik częściowy
jako `liveRegion` dla TalkBack; teksty `karta.glos.stt.*` PL/EN
(katalog 334/334). Logika stanów jako wykonywalny model
`chatcore/stt_system.py` (mapowanie kodów błędów usługi, fail-closed
bez uprawnienia/usługi). Testy nowe 18/18 (`test_stt_system.py`:
logika + audyt statyczny Androida, w tym brak mocka STT w module
Głos, uprawnienie tylko po akcji użytkownika i brak nagrywania).
Pełny przebieg po zmianie (unittest): chatcore 326/326, Game
Builder 84/84, App Builder 17/17, łącznie 427/427. Nadal mockiem:
inferencja GGUF (czat; wagi + build natywny llama.cpp JNI/NDK)
oraz transkrypcja plików WAV w kolejce `voice_pipeline.py`
(whisper.cpp po intake licencji i wag). Kompilacja Kotlin i
zachowanie na telefonie nadal czekają na przebudowę APK (pamięć
środowiska) i test na urządzeniu — bramki wydania bez zmian.
Bez LICENSE. Zapis na GitHub/main czeka na decyzję Andrzeja
(razem z porannym TTS); praca wyłącznie lokalna.

## Pętla głosowa czatu (2026-12-31 wieczorem)

Moduł Głos domknięty w pętlę z czatem: rozpoznany i edytowalny
tekst z prawdziwego STT systemowego wysyłany jest przyciskiem
„Wyślij do czatu" do tej samej, współdzielonej historii czatu,
którą pokazuje moduł Czat (`chatHistory` + `onAppend` do
DataStore z aktywności głównej, wspólny helper `chatExchange`
w `AppChatCards.kt` używany przez `ChatCard` i `VoiceCard`) —
wiadomość głosowa pojawia się w module Czat jak zwykła wiadomość
użytkownika, a odpowiedź daje obecny silnik czatu: mock
fail-closed jawnie oznaczony `[mock, tura N]` w treści, bez
udawania inferencji GGUF (numer tury liczony z historii, spójnie
dla czatu tekstowego i głosowego). Pusty tekst nie wysyła nic,
w trakcie słuchania wysyłka jest zablokowana. Ostatnią odpowiedź
asystenta z historii odsłuchuje karta TTS tym samym prawdziwym
TTS systemowym (przycisk „Odsłuchaj ostatnią odpowiedź", język
PL/EN z ustawień, Stop zatrzymuje kolejkę; brak odpowiedzi albo
niegotowy silnik to uczciwy komunikat, nic nie jest mówione po
cichu). Uprawnienie mikrofonu nadal wyłącznie po kliknięciu
Słuchaj, audio nadal nie jest nagrywane ani zapisywane. Teksty
`karta.glos.petla.*` PL/EN (10 kluczy, katalog 344/344,
`Strings.kt` zregenerowane 1:1 z `chatcore/i18n.py`), TalkBack:
wrappery przycisków (48 dp, `enabled` w `A11yButton`), nagłówki
semantyczne, `liveRegion` dla stanu wysyłki/odsłuchu i ostatniej
odpowiedzi. Logika jako wykonywalny model `chatcore/voice_loop.py`
(na modelach `stt_system.py`/`tts_system.py` i silniku
`chatcore/chat.py`). Testy nowe 18/18 (`test_voice_loop.py`:
logika + audyt statyczny Androida); pełny przebieg po zmianie
(unittest, faktycznie uruchomiony): chatcore 344/344, Game
Builder 84/84, App Builder 17/17, łącznie 445/445 (baseline
427/427 przed pętlą). Nadal mockiem: inferencja GGUF (czat; wagi
+ build natywny llama.cpp JNI/NDK) oraz transkrypcja plików WAV
w kolejce `voice_pipeline.py` (whisper.cpp po intake licencji
i wag). Kompilacji Kotlin/APK nie forsowano (brak JDK w
środowisku, mało pamięci) — weryfikacja audytem statycznym
testami jak dotychczas; zachowanie na telefonie czeka na
przebudowę APK i test na urządzeniu, bramki wydania bez zmian
(6 przeszło / 4 czeka / 0 fail). Bez LICENSE, kod własny, bez
sekretów. Zapis na GitHub/main nadal czeka na decyzję Andrzeja
(razem z TTS+STT z tego dnia); praca wyłącznie lokalna.

## Adapter AgentRuntime dla produkcji

Dodano `chatcore/production_runtime.py`. Adapter wymaga statusu READY,
uruchamia wykonawcę przez `AgentRuntime`, wymaga poprawnego
`artifact_id` i pozostawia wynik w REVIEW. Błędy wykonawcy, brak artefaktu,
błędna ścieżka artefaktu i brak zgody kosztowej są fail-closed jako REJECTED.
Dodano także adapter `run_mcp_job` oparty o kontrakt `call_tool`.

Weryfikacja świeżego checkoutu: **PASS-SIM — 15/15 testów**:
9 testów orkiestratora + 6 testów adaptera. Rzeczywisty transport
OMEGA-MCP-Server, generatory mediów, render, GPU, Android i HIL: **NOT_RUN**.

## Korekta roadmapy — APK Mobile-First

APK nie jest już etapem końcowym. Nowa kolejność wymaga budowy i testowania natywnej aplikacji Android od pierwszego etapu:

1. baza APK i smoke test;
2. ProductionOrchestrator/AgentRuntime oraz ekran projektów i agentów;
3. Photo Studio;
4. Cinema Studio od briefu do klipu 30 s i timeline;
5. montaż filmu do 7200 s;
6. Game Factory i buildy;
7. integracje repozytoriów;
8. Android HIL, desktop/GPU HIL i pełne demonstracje.

Każdy kolejny etap musi dostarczyć kod, testy, funkcję dostępną w APK, log dowodu i artefakt builda. Brak emulatora/urządzenia oznacza NOT RUN lub PASS-SIM, nigdy PASS-HIL.
