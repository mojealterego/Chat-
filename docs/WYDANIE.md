# Chat+ — lista wydania

Bramki przed publikacją. Stan na 2026-12-30, gałąź `main`.
Koszt 0 zł, offline-first. **Bez LICENSE** — decyzja Andrzeja
2026-12-30: kontynuować bez LICENSE, pliku nie dodajemy.

Sprawdzenie lokalne (co przeszło / co czeka / co blokuje):

```text
python3 -m chatcore.release_gate --run-tests
python3 -m chatcore.release_gate --apk <zbudowany.apk> --strict
```

Skrypt: `chatcore/release_gate.py`. Stany: `OK` — bramka przeszła
na podstawie plików w repo; `CZEKA` — wymaga urządzenia, intake
wag albo buildu natywnego (nie udajemy, że przeszła); `FAIL` —
blokuje wydanie. Kod wyjścia 1 przy `FAIL`, `--strict` dokłada 2,
gdy cokolwiek czeka.

## Bramki

| # | Bramka | Kryterium | Stan 2026-12-30 |
|---|---|---|---|
| 1 | Testy | pełny przebieg lokalny wszystkich modułów zielony | OK — 234/234 (224 + 10 bramek wydania) |
| 2 | 16 KB | `check_16kb.py` na zbudowanym APK: PT_LOAD ≥ 16384 B każdej .so; flaga `-Wl,-z,max-page-size=16384` w CMake | CZEKA — konfiguracja gotowa; próby przebudowy 2026-12-30 wieczorem (offline, -Xmx640m/-Xmx512m, 1 worker, bez daemona) padły na starcie daemona Gradle przy ok. 200–330 MB wolnej pamięci, APK nie powstał; flagi niskopamięciowe w `gamebuilder/android/gradle.properties`, kolejna próba wymaga zgody Andrzeja i pamięci |
| 3 | Play AI policy | oznaczenie treści AI PL/EN, zgłaszanie w aplikacji, filtr, provenance assetów AI, log audytu | OK w kodzie (`gamebuilder/policy.py`, UI); potwierdzenie na urządzeniu z bramką 8 |
| 4 | NOTICE | 37/37 pozycji przypiętych wersją, NOTICE kompletny, nic copyleft w APK | OK |
| 5 | Prywatność | sejf Keystore, eksport/import z SHA-256 fail-closed, usuwanie z potwierdzeniem, brak sekretów w repo, bez LICENSE | OK |
| 6 | Dostępność | cele ≥48 dp, `contentDescription`, nagłówki semantyczne, kontrast ≥4,5:1, PL/EN | OK w audycie kodu; TalkBack na urządzeniu z bramką 8 |
| 7 | Wydajność | budżety modułów, strażnik termiczny ADPF, APK bez wag ≤150 MB, benchmark smoke w budżetach | OK lokalnie; Perfetto na urządzeniu z bramką 8 |
| 8 | Urządzenie | przebudowa APK z nawigacją modułów, instalacja na telefonie, przejście modułów, TalkBack, 16 KB na żywym APK; dowód w `docs/WYDANIE-URZADZENIE.md` | CZEKA — pamięć środowiska blokuje Gradle, telefon u Andrzeja |
| 9 | Wagi GGUF | intake per wariant: SHA-256 pliku, licencje Gemma / DeepSeek-R1 / Falcon-H1 zweryfikowane, pierwszy model `ready` (Granite 4.0) | CZEKA — katalog gotowy, hashe nieuzupełnione, mock fail-closed |
| 10 | NDK / llama.cpp | checkout llama.cpp `f7b4d5d`, `LLAMA_CPP_DIR`, build natywny opt-in, inferencja na urządzeniu | CZEKA — szkielet JNI gotowy, brak NDK w środowisku |

## Kolejność domknięcia

1. Środowisko z pamięcią albo telefon: przebudowa APK
   (`assembleDebug`, potem release z R8 i własnym kluczem
   podpisywania Andrzeja — klucza nie trzymamy w repo).
2. `python3 -m chatcore.release_gate --run-tests --apk <apk>`
   — bramka 16 KB na żywym pliku.
3. Test na urządzeniu: moduły, TalkBack, termika; wynik zapisać
   w `docs/WYDANIE-URZADZENIE.md` (zamyka bramkę 8).
4. Intake wag Granite 4.0: SHA-256 do katalogu, model `ready`,
   build NDK z llama.cpp `f7b4d5d`, inferencja na telefonie
   (zamyka bramki 9–10).
5. Dopiero wtedy: `--strict` ma dać 0 i można mówić o wydaniu.
   Publikacja w Google Play to osobna decyzja Andrzeja (konto
   dewelopera, formularze Data safety i AI disclosure).

## Poza listą (świadomie)

- LICENSE własnego kodu: bez LICENSE, decyzja zamknięta.
- TTS: intake licencji Kokoro/Chatterbox albo Piper za zaporą —
  mock ciszy nie blokuje wydania czatu/Game/App Buildera, ale
  prawdziwa synteza wchodzi dopiero po intake.
- Adaptery BYOL (Unity/UE, Cloud Forge, monetyzacja): kontrakty,
  poza wydaniem 0 zł.
