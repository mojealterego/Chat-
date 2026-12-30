# NewGPT — inwentaryzacja paczki do Chat+

Data inwentaryzacji: 2026-12-30. Metoda: tylko odczyt listy ZIP oraz tekstów
README/manifestów (w sandboxie `/opt/hatch/bin/run-sandboxed`). Nic nie
rozpakowano i nie wykonano żadnego kodu z paczki.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `NewGPT-main _1_.zip` |
| SHA-256 | `0f5f1c87d4e500e23d06910dfc3ef23e3cb56c8aa00576382d918d37ef0dfcb0` |
| Rozmiar ZIP | 2 195 367 B (2,09 MiB) |
| Wpisy w ZIP | 862 (747 plików, 115 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 7 145 638 B (6,81 MiB), współczynnik ≈ 3,25 |
| Katalog główny w paczce | `NewGPT-main/` |
| Bezpieczeństwo ZIP | brak ścieżek bezwzględnych/`..`/backslash (zip-slip), brak symlinków, brak wpisów szyfrowanych, brak oznak bomby ZIP |
| Licencja | **brak pliku LICENSE w paczce** — licencja kodu niezweryfikowana z paczki; namespace `com.mojealterego.newgpt` wskazuje na własny projekt użytkownika |
| Decyzja dla Chat+ | **włączyć** |
| Priorytet | **5/5** (5 = najwyższy) |

## Co to jest

Natywny klient Android AI (Kotlin + Jetpack Compose, Clean Architecture/MVI)
z inferencją chmurową i lokalną. Według README: Room jako źródło prawdy
historii czatu, Ktor, klucze API w szyfrowanych preferencjach opartych o
Android Keystore, strategie dostawców OpenAI / Anthropic / Google Gemini /
endpointy zgodne z OpenAI / **lokalny GGUF**, import plików `.gguf` przez
Storage Access Framework, warstwa agentów z Agent Builderem oraz moduły
eksperymentalne („Cognitive OS”: pamięć bitemporalna, RAG, routing modeli).
Lokalny GGUF: llama.cpp v0.4.1 przypięte przez CMake FetchContent, most JNI,
streaming tokenów do Kotlina. Wersja aplikacji z `app/build.gradle.kts`:
1.4.6 (versionCode 4), minSdk 26, targetSdk/compileSdk 36, ABI arm64-v8a
i x86_64. README wprost zaznacza, że kompilacja APK nie została zweryfikowana
w środowisku autora — build i testy na urządzeniu pozostają do potwierdzenia.

## Spis treści paczki (główne elementy)

- `app/` — 548 plików; w tym `app/src/main/` 332, `app/src/test/` 201,
  `app/src/androidTest/` 13. 517 plików `.kt` w całej paczce.
- `docs/` — 113 plików (w tym `docs/research/` 101, m.in. duże CSV
  traceability), `tools/internal-ci/` — 71 plików (własny runner CI w Pythonie).
- Pliki w korzeniu: `README.md`, `README2.md`, `AGENTS.md`, `ROADMAP.md`,
  `ROADMAPPRO.md`, `CONNECTED_APPS.md`, `GRANT_PITCH.md`, `THIRD_PARTY.md`,
  `build.gradle.kts`, `settings.gradle.kts`, `gradle.properties`,
  `codemagic.yaml`, `.gitlab-ci.yml`.
- Rozszerzenia: `.kt` 517, `.md` 105, `.py` 58, `.csv` 15, `.xml` 10,
  `.java` 6, `.svg` 6, `.b64` 6.
- Brak plików modeli (`.gguf`/`.onnx`/`.safetensors`) i brak binariów
  `.apk`/`.so` w paczce — model importuje użytkownik, llama.cpp pobiera
  FetchContent przy buildzie.

## Licencje i zależności (zweryfikowane z paczki)

- Brak `LICENSE`/`COPYING`/`NOTICE` — przed publikacją/włączeniem do repo
  dodać własną licencję; nie zakładać licencji na podstawie samego README.
- `THIRD_PARTY.md`: llama.cpp v0.4.1 (CMake FetchContent + JNI; plik odsyła
  po licencję do projektu upstream — nazwy licencji w paczce nie podano,
  zweryfikować przy włączeniu) oraz Eclipse JGit 7.8.1
  (EDL 1.0 / EPL 2.0, dual-licensed) i SLF4J NOP 2.0.20.
- Zależności Gradle m.in. Compose BOM 2026.06.01, Hilt 2.57.1, Kotlin 2.3.21,
  AGP 8.13.2 — licencje zależności do zebrania przy buildzie.

## Sekrety i treści NSFW

- Pliki sekretopodobne (tylko nazwy): brak `.env`, `.pem`, `.key`,
  credentials itp. Jedyna nazwa z „token” to test
  `app/src/test/java/com/mojealterego/newgpt/domain/cognitive/ToolExecutionApprovalTokenTest.kt`.
  Konfiguracja podpisu release czytana jest ze zmiennych środowiskowych
  (nazwy zmiennych w `app/build.gradle.kts`, bez wartości).
- Treści NSFW: nie stwierdzono (brak nazw plików wskazujących na NSFW).

## Wkład do Chat+

To praktycznie gotowy szkielet Chat+: czat Android z lokalnymi modelami GGUF
(import SAF, JNI/llama.cpp, streaming), historia w Room, bezpieczne
przechowywanie kluczy, opcjonalni dostawcy chmurowi, agenci i ustawienia.
Najcenniejsze do przejęcia: warstwa GGUF/JNI, import modeli, strategie
dostawców, model danych czatu i testy. Moduły eksperymentalne (Cognitive OS,
neuromorficzne) włączać selektywnie, po benchmarkach — README samo je izoluje.

## Decyzja

**Włączyć, priorytet 5/5.** Warunki: dodać plik licencji, zweryfikować
licencję llama.cpp z upstream, potwierdzić build (`assembleDebug`,
`testDebugUnitTest`) i działanie GGUF na fizycznym urządzeniu.
