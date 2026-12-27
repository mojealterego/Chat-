# Chat+ — Roadmap główna integracji i rozwoju

> Zasada realizacji: kolejno, na gałęzi `main`, bez kasowania źródeł i bez deklarowania PASS bez wykonanych testów. Każdy punkt ma kryteria akceptacji. Zewnętrzne projekty są materiałem referencyjnym; do produktu trafiają wyłącznie legalne, bezpieczne i uzasadnione adaptery/implementacje.

## 0. Reguły architektury i dostaw

- [x] 0.1 Niezależna aplikacja Chat+ z własnym application ID `io.github.mojealterego.chatplus`.
- [x] 0.2 Provider-agnostic direction i jawne adaptery dostawców.
- [x] 0.3 Zachowanie oryginalnych APK/ZIP jako materiału do statycznej analizy; brak rebrandingu podpisanych APK.
- [x] 0.4 Audyt ZIP bez wykonywania kodu oraz inwentarze SHA-256 dla dotychczasowych partii.
- [ ] 0.5 Ustalić jednolity rejestr provenance: źródło, commit/revision, licencja, SHA-256, status per plik, decyzja integracyjna.
- [ ] 0.6 Dodać SBOM i licencje NOTICE dla każdego importowanego komponentu.
- [ ] 0.7 Dodać bramkę supply-chain: pinned revisions, checksum/signature, dependency audit, reproducible build.
- [ ] 0.8 Ustalić limity rozmiarów, retencji, magazynowania i politykę Git LFS dla dużych materiałów źródłowych.

## 1. Repozytorium i architektura platformy

- [ ] 1.1 Zdefiniować moduły Clean Architecture: domain, application/use-cases, data/adapters, platform, UI.
- [ ] 1.2 Zdefiniować stabilne kontrakty: `InferenceEngine`, `ModelRepository`, `AgentRuntime`, `ToolExecutor`, `MessagingProvider`, `ObjectStorage`.
- [ ] 1.3 Dodać wspólny model stanów UI: Idle, Loading, Success, Empty, Error, Cancelled, Offline.
- [ ] 1.4 Dodać wspólny mechanizm błędów, retry policy, cancellation, timeout i idempotency keys.
- [ ] 1.5 Dodać lokalną kolejkę operacji offline-first, synchronizację i jawne rozwiązywanie konfliktów.
- [ ] 1.6 Dodać bezpieczne logowanie z redakcją tokenów, promptów, numerów telefonu i danych osobowych.
- [ ] 1.7 Dodać metryki p50/p95/p99, pamięć, CPU/GPU, energię, temperaturę, sieć i klatki UI.
- [ ] 1.8 Zbudować lokalny zestaw symulatorów: offline, timeout, 429, 5xx, przerwane pobieranie, brak miejsca, brak pamięci, konflikt i restart procesu.
- [ ] 1.9 Ustalić test pyramid: unit, contract, integration, instrumentation, E2E; krytyczna logika 100% pokrycia.
- [ ] 1.10 Dodać wewnętrzny skrypt walidacyjny i raport artefaktów; CI jest dodatkową kontrolą, nie jedynym źródłem prawdy.

## 2. Modele AI — GGUF, Hugging Face i inferencja lokalna

### 2.1 Katalog i pobieranie
- [x] 2.1.1 Rozpoznawanie repozytorium Hugging Face i przypinanie rewizji do pełnego commit SHA.
- [x] 2.1.2 Listowanie plików GGUF, rozmiaru i metadanych LFS.
- [x] 2.1.3 Pobieranie HTTPS przez WorkManager, wznowienie Range, retry i kontrola rozmiaru.
- [x] 2.1.4 Opcjonalny token Hugging Face szyfrowany przez Android Keystore.
- [x] 2.1.5 App-private model storage i walidacja ścieżek.
- [ ] 2.1.6 Uruchomić i potwierdzić wszystkie testy katalogu i downloadera na Gradle/Android.
- [ ] 2.1.7 Dodać pobieranie z kontrolą ETag/If-Range, stabilne retry po zmianie sieci i testy serwera ignorującego Range.
- [ ] 2.1.8 Dodać zarządzanie miejscem: quota, przenoszenie, usuwanie, czyszczenie osieroconych .part i odzyskiwanie po ubiciu procesu.
- [ ] 2.1.9 Dodać per-model manifest: repo, revision SHA, plik, quantization, rozmiar, LFS hash, licencja i data pobrania.
- [ ] 2.1.10 Dodać jawne ostrzeżenia licencyjne i wymagania gated/private HF; nie omijać dostępu ani warunków modelu.

### 2.2 Import lokalny
- [ ] 2.2.1 Import GGUF przez Android Storage Access Framework.
- [ ] 2.2.2 Bezpieczny staging do app-private storage, limity, kontrola wolnego miejsca i atomowa finalizacja.
- [ ] 2.2.3 Walidacja GGUF header/metadata, rozmiaru i SHA-256; odrzucanie plików uszkodzonych i nieobsługiwanych.
- [ ] 2.2.4 Testy symlink/path traversal, plików specjalnych, TOCTOU, pliku podmienionego podczas kopiowania i braku miejsca.
- [ ] 2.2.5 Rozpoznawanie architektury modelu, tensorów i kwantyzacji z jawnie nieobsługiwanymi przypadkami.

### 2.3 Runtime inferencji
- [ ] 2.3.1 Wprowadzić domenowy kontrakt `InferenceEngine` bez zależności od llama.cpp.
- [ ] 2.3.2 Zbudować FakeInferenceEngine do testów use-case i stanów UI.
- [ ] 2.3.3 Zintegrować przypiętą wersję llama.cpp przez Android NDK/JNI dla `arm64-v8a`; CPU jako pierwszy backend.
- [ ] 2.3.4 Zarządzać JNI lifecycle: load, generate, stream, cancel, unload, release i recovery po wyjątku natywnym.
- [ ] 2.3.5 Dodać streaming tokenów, backpressure, anulowanie, pauzę UI i odtwarzanie stanu po rotacji/restart.
- [ ] 2.3.6 Dodać preflight RAM/KV cache, context limits, batch, threads, mmap/mlock oraz blokadę niebezpiecznych konfiguracji.
- [ ] 2.3.7 Dodać profile per model i urządzenie; nie zakładać, że maksymalny context działa na każdym telefonie.
- [ ] 2.3.8 Dodać testy: model poprawny, uszkodzony, nieobsługiwana architektura, OOM, anulowanie, unload, długi prompt i równoległe żądania.
- [ ] 2.3.9 Dodać benchmark TTFT, token/s, p50/p95/p99, RAM peak, temperaturę i energię.
- [ ] 2.3.10 Dopiero po CPU PASS zbadać Vulkan/GPU offload; backend opcjonalny z bezpiecznym fallbackiem CPU.
- [ ] 2.3.11 Dodać wybór aktywnego modelu, kilka instalacji, izolację sesji i brak przypadkowego mieszania kontekstów.
- [ ] 2.3.12 E2E: pobierz z HF → zweryfikuj → załaduj → rozmowa offline → anuluj → zwolnij pamięć → ponownie uruchom.

## 3. Agent Runtime i Antigravity

- [ ] 3.1 Zdefiniować `AgentRuntime` i kontrakt narzędzi niezależny od konkretnego projektu Antigravity.
- [ ] 3.2 Przeprowadzić per-file review Antigravity Android; ustalić licencję, autorstwo, pochodzenie i zależności przed kopiowaniem.
- [ ] 3.3 Przeprowadzić per-file review Antigravity-main (AGPL-3.0); wybrać adapter/protokół albo osobny proces, bez nieświadomego łączenia copyleft.
- [ ] 3.4 Ocenić Antigravity Python SDK (Apache-2.0) jako opcjonalny adapter backendowy; pinning wersji i testy kontraktowe.
- [ ] 3.5 Ocenić CLI; zakazać nieprzypiętych instalatorów typu curl-pipe-shell i nieograniczonego shell execution.
- [ ] 3.6 Dodać sandbox workspace, allowlist komend, limity CPU/RAM/czasu, kontrolę ścieżek i jawne potwierdzenia działań.
- [ ] 3.7 Dodać permission scopes dla plików, sieci, terminala, aplikacji i danych użytkownika.
- [ ] 3.8 Dodać agent trace z redakcją sekretów, replay testów i deterministyczne mock tools.
- [ ] 3.9 Dodać recovery: przerwane zadanie, checkpoint, retry idempotentne, timeout, cancellation i konflikt agentów.
- [ ] 3.10 Dodać benchmark jakości agentów, skuteczności narzędzi i regresji promptów.

## 4. Narzędzia programistyczne, bezpieczeństwo i skills

- [ ] 4.1 Zakończyć per-file review Awesome GameDev Agent Skills; import tylko zweryfikowanych instrukcji, Apache-2.0, NOTICE i provenance.
- [ ] 4.2 Dodać katalog Skills z manifestami, routingiem, wersjami, uprawnieniami i testami.
- [ ] 4.3 OpenHack: tylko odizolowany backend i import zwalidowanych findings; AGPL-3.0, jawny wybór providera i jawne ujawnianie wysyłanych fragmentów kodu.
- [ ] 4.4 Firmware analysis: hash wejścia, izolowany ekstraktor, limity i statyczny raport; bez importu exploitów/PoC.
- [ ] 4.5 Termux/NetHunter: utrzymywać wyłącznie bezpieczny, nie-desktrukcyjny adapter; bez rootowania w tle, uninstall, rm -rf i pobierania HTTP.
- [ ] 4.6 SearchSploit: tylko lokalny indeks advisory/CVE i linki do upstream; bez automatycznego uruchamiania exploitów.
- [ ] 4.7 Dodać SBOM, SAST, secret scan, dependency/license audit i testy path traversal/injection/concurrency.
- [ ] 4.8 Utrzymywać niekompatybilne lub licencyjnie niejasne projekty w kwarantannie.

## 5. Komunikacja — SMS, Twilio i numer telefonu

- [ ] 5.1 Zdefiniować `MessagingProvider` i `PhoneNumberParser` w domenie.
- [ ] 5.2 Twilio: adapter HTTPS API z idempotency, status callbacks, retry, limitem kosztów i redakcją numerów.
- [ ] 5.3 Dodać lokalny fake SMS provider symulujący accepted, delivered, failed, timeout, duplicate callback i 429.
- [ ] 5.4 Dodać kontrolę opt-in, zgody, politykę retencji, rate limits i ochronę przed nadużyciami.
- [ ] 5.5 Zbudować natywny Compose PhoneNumberField na bazie standardów E.164 i aktualnych metadanych regionów; nie portować starego Angular/Ionic runtime.
- [ ] 5.6 SMS-MAN: nie integrować skryptów rotacji numerów i obciążeniowych aktywacji; ewentualny adapter tylko po legalnej specyfikacji i ograniczeniu kosztów.
- [ ] 5.7 E2E: utworzenie wiadomości → kolejka → provider mock → callback → stan UI; test duplikatów i awarii.

## 6. Magazyn danych i infrastruktura GPU

- [ ] 6.1 Zdefiniować `ObjectStorage` / `ArchiveStorage` i kontrakt niezależny od dostawcy.
- [ ] 6.2 dCache: ocenić wyłącznie jako zewnętrzny serwer storage connector; AGPL/LGPL/BSD i wymagania Java 21 wykluczają bezpośrednie wbudowanie w Android.
- [ ] 6.3 Open-IOV: utrzymać jako oddzielny profil infrastruktury Linux/KVM/NVIDIA; nie traktować jako runtime Android/GGUF.
- [ ] 6.4 Dodać fake object storage do testów offline, błędów, retry, checksum, multipart i konfliktów.
- [ ] 6.5 Dodać politykę retencji, szyfrowania, wersjonowania, quota i odzyskiwania.

## 7. APK intake i zasoby lokalizacyjne

- [x] 7.1 Audyt ZIP bez ekstrakcji/wykonywania i SHA-256 dla przekazanych archiwów.
- [x] 7.2 Analiza pierwszej partii CVR: moduły, locale, placeholdery, powtarzające się opaque keys.
- [ ] 7.3 Kontynuować per-file review zasobów APK; nie kopiować cudzych zasobów do produktu bez uzasadnienia i licencji.
- [ ] 7.4 Dokończyć porównanie wszystkich locale i ustalić semantykę partial override, szczególnie pt-rBR.
- [ ] 7.5 Walidować formaty CVR/XML/JSON, placeholdery, kolejność i fallback Android/Compose.
- [ ] 7.6 Zbudować własne kompletne string bundles Chat+ i testy lokalizacji, plural, RTL, dostępności i formatowania.
- [ ] 7.7 Nie deklarować instalacyjnego APKM setu jako kompletnego bez brakującego base.apk.

## 8. Testy, wydajność i jakość wydania

- [ ] 8.1 Ustalić baseline dla cold start, TTFT, token/s, RAM, battery, network, frame time.
- [ ] 8.2 Testy unit dla polityk domenowych, parserów, stanów, idempotency i retry.
- [ ] 8.3 Testy integracyjne adapterów z lokalnymi symulatorami i kontrolowanymi fixture.
- [ ] 8.4 Testy Android instrumentation dla SAF, WorkManager, Keystore, JNI i lifecycle.
- [ ] 8.5 E2E na urządzeniu ARM64: online/offline, restart procesu, OOM, uszkodzony model, sieć zmienna.
- [ ] 8.6 Blue Team: secrets, injection, path traversal, zip slip/bomb, symlinks, TOCTOU, race conditions, SSRF, unsafe shell, parser native.
- [ ] 8.7 Raporty PASS/FAIL z komendą, środowiskiem, commit SHA, czasem i artefaktami.
- [ ] 8.8 Rollback migracji i wersji modeli/adapterów.
- [ ] 8.9 APK dopiero po zamknięciu wymaganych bramek i pełnej regresji.

## 9. Zasady przyjmowania kolejnych paczek

Dla każdej nowej paczki:
1. Zachować oryginał i wyliczyć SHA-256.
2. Zbadać ZIP CRC, ścieżki, symlinki, duplikaty, szyfrowanie, limity i pliki specjalne bez uruchamiania zawartości.
3. Zbudować pełny inwentarz per plik: ścieżka, rozmiar, hash, typ, licencja, ryzyko, decyzja.
4. Przeprowadzić per-file review; nie oznaczać całego projektu jako ulepszonego na podstawie samego README.
5. Porównać z istniejącymi modułami i usunąć dublowanie przez wspólne kontrakty, nie przez mechaniczne kopiowanie.
6. Zaktualizować tę roadmapę i rejestr integracji przed rozpoczęciem implementacji.
7. Zmiany wprowadzać sekwencyjnie na `main`, bez kasowania i bez nowych gałęzi.
8. Każdą bramkę zamknąć testami; nie deklarować PASS na podstawie samej inspekcji tekstu.

## 10. Kryteria ukończenia platformy

Chat+ może zostać uznany za gotowy dopiero, gdy:
- każdy moduł ma właściciela, kontrakt, status i testy;
- lokalne GGUF można importować i uruchamiać offline;
- HF download jest odporny na przerwania i kryptograficznie weryfikowany, gdy Hub udostępnia hash;
- agent runtime działa w sandboxie i ma kontrolę uprawnień;
- adaptery zewnętrzne nie obchodzą licencji, kosztów ani zabezpieczeń;
- krytyczne ścieżki mają testy unit/integration/E2E;
- p50/p95/p99, RAM, energia i frame time są mierzone;
- pełna regresja przechodzi na wspieranych urządzeniach;
- wydanie i rollback są powtarzalne.

## Załączniki i rejestry

- [Audyt integracji batch 002](docs/integrations/batch-002-architecture-assessment.md)
- [Inwentarz ZIP batch 002](docs/integrations/batch-002-archive-inventory.json)
- [Audyt zewnętrznych narzędzi batch 001](docs/integrations/external-tool-assessment.md)
- [Rejestr plik-po-pliku](docs/integrations/per-file-work-log.md)
- [GGUF i Hugging Face](docs/models/gguf-huggingface.md)
- [Audyt zasobów CVR](docs/apkm/base-open-values-cvr-audit.md)

