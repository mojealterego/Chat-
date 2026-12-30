# Rdzeń natywny: llama.cpp przez JNI/NDK

Włączanie rdzenia czatu Chat+ po intake (37/37 przypiętych,
`docs/INTAKE-10-I-RDZEN.md`). llama.cpp jest **zależnością**, nie
kopią w tym repozytorium.

## Zależność przypięta

- Repo: `mojealterego/llama.cpp` (fork), gałąź master,
  commit **`f7b4d5d`** (rejestr `docs/COMPONENTS.md` poz. 53,
  `docs/PRZYPINANIE-WERSJI.md`).
- Licencja: MIT (The ggml authors); `licenses/` i `vendor/`
  weryfikowane osobno przed dystrybucją. Wpis atrybucji jest
  w `NOTICE` w korzeniu repo; przy buildzie wydaniowym dołączyć
  tekst LICENSE z przypiętego commita.
- Żaden kod llama.cpp nie jest kopiowany do Chat-. Własny jest
  tylko klej JNI (`app/src/main/cpp/chatplus_llama_jni.cpp`)
  i warstwa Kotlin (`ModelEngine.kt`), zgodne z kontraktami
  `chatcore/contracts.py` (ModelEngine) i `chatcore/chat.py`.

## Pobranie dokładnie przypiętego commita

```bash
git clone https://github.com/mojealterego/llama.cpp.git
cd llama.cpp && git checkout f7b4d5d   # nie ruchomy HEAD
```

Submoduł gita celowo nie jest deklarowany przez push tekstowy
(gitlink to nie plik tekstowy); po pierwszym lokalnym buildzie
można dodać `git submodule add` na tym samym commicie.

## Build z warstwą natywną (opt-in)

Wymaga Android NDK + CMake 3.22.1 (SDK Manager). Bez właściwości
build działa jak dotąd, czat na mocku deterministycznym.

```bash
cd gamebuilder/android
./gradlew :app:assembleDebug \
  -Pchatplus.native=true \
  -Pchatplus.llamaDir=/sciezka/do/llama.cpp
python3 ci/check_16kb.py app/build/outputs/apk/debug/app-debug.apk
```

- Bez `-Pchatplus.llamaDir` CMake buduje uczciwy stub JNI: te same
  symbole, `nativeLoad` zwraca -100, Kotlin raportuje brak silnika
  i zostaje na mocku. Stub nigdy nie udaje odpowiedzi modelu.
- Tylko ABI 64-bit (`arm64-v8a`, `x86_64`), `useLegacyPackaging=false`,
  linkowanie z `-Wl,-z,max-page-size=16384`; bramka
  `ci/check_16kb.py` sprawdza wyrównanie PT_LOAD ≥ 16384 B każdej
  biblioteki .so (16 KB page size, wymóg Google Play).

## Model GGUF: fail-closed

Jak `chatcore/manager.py`: model ładuje się tylko, gdy katalog
(`chatcore/catalog.py`) ma SHA-256 wariantu, plik istnieje i hash
się zgadza; GGUF otwierany mmap. Bez tego `LlamaCppModelEngine`
rzuca wyjątek, a UI pokazuje status i działa na mocku. Wagi nie
są w repo; intake wag (Granite 4.0 jako pierwszy `ready`) to
osobny krok.

## Stan weryfikacji

Szkielet, kontrakty i testy kontraktów
(`gamebuilder/tests/test_native_llama.py`) są na main. Build APK
z warstwą natywną i test na urządzeniu czekają na środowisko
z NDK i pamięcią — nie są jeszcze zweryfikowane.
