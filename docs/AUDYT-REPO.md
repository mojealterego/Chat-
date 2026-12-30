# Chat+ — audyt repozytorium (2026-12-31)

Zakres: `mojealterego/Chat-`, gałąź `main`, HEAD audytu
`8a3e3be`. Audyt statyczny (odczyt tekstu plików, bez
uruchamiania kodu z repozytorium) i spójności dokumentacji.

## 1. Zawartość

- 656 plików, ok. 27 MB z historią; 572 pliki tekstowe,
  84 binarne (48 archiwów provenance `.json.gz` w
  `source-archives/` i 36 sidecarów APKM — materiał
  archiwalny/audytowy, nie kod aplikacji).
- Największe katalogi: `android/` 176, `gamebuilder/` 106,
  `docs/` 83, `chatcore/` 66, `source-archives/` 59,
  `apkm/` 52, `intake/` 27, `tools/` 26, `tests/` 23,
  `appbuilder/` 13, `integrations/` 13.
- Jeden plik pusty: `gamebuilder/android/app/proguard-rules.pro`
  (standardowy placeholder Gradle, celowy).
- Duplikaty treści: tylko celowe — ikona launcher/round,
  36 identycznych sidecarów APKM oraz przykład
  `mala-gra-2d.json` w assets Androida i w `examples/`
  (ten sam plik źródłowy, pilnowany testami).

## 2. Testy

- Definicje testów policzone statycznie: chatcore 283,
  Game Builder 84, App Builder 17 — razem **384**, zgodnie
  ze STATUS (384/384) i komunikatem commita `8a3e3be`.
- Osobny, starszy zestaw `tests/` (audyt archiwów/APKM):
  287 definicji, poza licznikiem 384.
- Pełny przebieg wykonawczy w tym audycie nie został
  ponowiony: pobrana kopia repozytorium nie przeszła
  kontroli ryzyka wykonania, więc kodu z niej nie
  uruchamiano. Ostatni pełny przebieg 384/384 jest
  zapisany w STATUS i historii commitów; ponowny przebieg
  wymaga zgody na uruchomienie kodu z kopii albo
  środowiska urządzenia/CI.

## 3. Spójność STATUS / README / NOTICE / rejestru

- Rejestr integracji: 235/235, fale 30/79/95/31, moduły
  53/33/31/27/27/26/14/13/7/4 — sumy zgodne z
  `docs/integracja-wszystkich.json`.
- Przypinanie wersji: 37/37, 0 do intake; `NOTICE` ma
  dokładnie 37 pozycji.
- Katalog PL/EN: 303 klucze PL i 303 EN, bez braków
  w żadną stronę.
- Brak pliku LICENSE — zgodnie z decyzją Andrzeja
  z 2026-12-30 (kontynuować bez LICENSE).
- Brak plików sekretów (`.env`, klucze, `credentials`).
- **Regresja znaleziona i naprawiona:** lista modułów
  w README (8 modułów) i w STATUS była nieaktualna —
  nawigacja Androida ma 23 moduły (doszły m.in. Chmura
  BYOK, Szukaj, Pamięć, Zadania, Notatki, Kalendarz).
  README i STATUS zaktualizowane w tym samym commicie;
  STATUS ma też datę 2026-12-31.

## 4. Martwe pliki i odnośniki

- Moduły Pythona bez żadnych odwołań: brak.
- Dokumenty nigdzie nieprzywoływane: 27, w tym 25
  historycznych raportów `docs/apkm/` oraz
  `branding/identity.md` i
  `docs/architecture/chatplus-android-shell.md`.
  To materiał archiwalny audytu APKM — zostaje, nie jest
  martwym kodem; ewentualne uporządkowanie to decyzja
  o archiwizacji, nie usunięcie.
- Uszkodzone linki względne w Markdown: brak prawdziwych;
  dwa trafienia `](start_span)` / `](end_span)` w
  `docs/OMEGA-GENESIS-2027.md` to artefakty cytowania
  z dokumentu źródłowego, nie linki.
- Znaczniki TODO/FIXME: 14, głównie w rejestrach
  integracji i eksporterach (świadome TODO w generowanym
  kodzie Godot/Kotlin), bez ukrytych niedokończonych
  funkcji w rdzeniu.

## 5. Wnioski

Repozytorium jest spójne: liczby w STATUS, README, NOTICE
i rejestrze zgadzają się ze stanem plików po naprawie
listy modułów. Otwarte pozostają znane bramki: przebudowa
APK i test na urządzeniu, intake wag GGUF, build natywny
llama.cpp JNI/NDK oraz ponowny pełny przebieg testów
wykonawczych po zgodzie/środowisku.
