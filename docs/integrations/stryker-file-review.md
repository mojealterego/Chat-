# StrykerOSS 6.5.1 — przegląd plików krytycznych

## Zakres materiału

Archiwum zawiera 1 296 plików: 1 157 tekstowych i 139 binarnych. Jest to osobna aplikacja Android na GPL-3.0 z root/chroot, JNI, terminalem, usługami instalacyjnymi i wieloma modułami bezpieczeństwa. Nie kopiuję jej do głównego APK Chat+ ani nie zmieniam podpisu upstream. Przegląd dotyczy przede wszystkim granic zaufania i plików, które mogą modyfikować system lub rozpakowywać niezaufane archiwa.

## Krytyczne pliki i ustalenia

### `terminal/.../setup/SetupThread.java`

- ZIP jest rozpakowywany przez `ZipInputStream` do katalogu staging.
- Nazwa wpisu trafia bezpośrednio do `new File(stagingPrefixPath, zipEntryName)`.
- Brakuje walidacji segmentów `..`, ścieżek absolutnych, separatorów Windows i kanonicznego sprawdzenia, czy cel pozostaje wewnątrz staging.
- Rozpakowywanie nie ma limitu liczby wpisów, łącznego rozmiaru, rozmiaru pojedynczego pliku ani czasu.
- `SYMLINKS.txt` jest parsowany jako zaufane dane i przekazuje ścieżki do `Os.symlink` bez walidacji celu/linku.
- Przed instalacją istniejący staging jest kasowany rekurencyjnie.

Wymagana poprawka przed użyciem: walidator ścieżek oparty na canonical path, limity ZIP, zakaz kolizji/duplikatów, zapis plików przez bezpieczne create-new, walidacja symlinków i rollback staging.

### `app/.../utils/GuestFiles.java`

- `stage()` składa docelową ścieżkę z `getShareRoot() + subdir + name`.
- Brak pełnego sprawdzenia canonical containment i normalizacji segmentów.
- Plik hosta jest kopiowany do współdzielonego katalogu; kontrola długości nie jest kontrolą integralności.
- Szerokie przechwytywanie `Throwable` maskuje błędy i utrudnia diagnostykę.

Wymagana poprawka: walidacja segmentów, canonical containment, limit rozmiaru, kopiowanie do pliku tymczasowego z atomowym rename, porównanie SHA-256 źródła i celu oraz jawne błędy.

### `app/.../install/InstallService.java`

- Część instalatorów rozwiązuje „latest release” dynamicznie przez parsowanie tekstu API GitHub.
- Pobierane archiwa ZIP/TAR.GZ są rozpakowywane do stałych ścieżek w `/tmp` bez jawnego sprawdzenia manifestu, checksum i bezpiecznych ścieżek.
- Wykorzystywane są `rm -rf` na stałych katalogach tymczasowych i instalacja binariów do `/usr/bin`.
- Wybór binarium w części przepływów opiera się na nazwie/rozmiarze pliku, a nie na podpisanym manifeście.

Wymagana poprawka: wersje przypięte do manifestu, SHA-256 z niezależnego źródła, unikalny katalog tymczasowy, walidacja ZIP/TAR przed ekstrakcją, ścisły allowlist ścieżek, atomowy deploy i rollback.

### `app/.../arsenal/ExploitDbInstaller.java`

- Usuwa katalog instalacyjny przez `rm -rf` przed pobraniem nowego checkoutu.
- Klonuje domyślną gałąź bez przypięcia commita i bez weryfikacji podpisu.
- Tworzy globalny symlink do `/usr/local/bin/searchsploit`.
- Brakuje transakcyjnej instalacji: błąd pobrania może pozostawić stan częściowy lub utracić poprzednią bazę.

Wymagana poprawka: przypięty commit, staging, weryfikacja pochodzenia i hashy, atomowe przełączenie, rollback, brak usuwania poprzedniej instalacji przed potwierdzeniem nowej.

## Zaimplementowana część defensywna w Chat+

Dodano `tools/firmware/triage.py` — niezależny workflow pierwszego etapu analizy firmware:
- plik wejściowy musi być zwykłym plikiem bez symlinka;
- limity rozmiaru i czasu;
- SHA-256 wejścia;
- uruchomienie Binwalk bez powłoki i bez ekstrakcji;
- raportuje sygnatury MIPS/SquashFS;
- jawnie raportuje, że nie wykonano ekstrakcji, Ghidra ani exploitów.

To narzędzie nie jest jeszcze pełnym odpowiednikiem oryginalnego workflow Ghidra i nie stwierdza, czy firmware jest podatny na CVE-2022-27255.

## Stan

Pliki krytyczne zostały przeanalizowane i ryzyka opisane. Oryginalny projekt Stryker nie został jeszcze zmodyfikowany ani zbudowany. Nie oznaczam żadnego z 1 296 plików Stryker jako ulepszonego. Przed włączeniem kodu do osobnej aplikacji towarzyszącej wymagany jest pełny audyt źródła, zależności, binariów, licencji i testów na urządzeniu.
