# Chat+ — Roadmap główna integracji i rozwoju

> Zasada realizacji: kolejno, na gałęzi `main`, bez kasowania źródeł i bez deklarowania PASS bez wykonanych testów. Każdy punkt ma kryteria akceptacji. Zewnętrzne projekty są materiałem referencyjnym; do produktu trafiają wyłącznie legalne, bezpieczne i uzasadnione adaptery/implementacje.

## 0. Reguły architektury i dostaw

- [x] 0.1 Niezależna aplikacja Chat+ z własnym application ID `io.github.mojealterego.chatplus`.
- [x] 0.2 Provider-agnostic direction i jawne adaptery dostawców.
- [x] 0.3 Zachowanie oryginalnych APK/ZIP jako materiału do statycznej analizy; brak rebrandingu podpisanych APK.
- [x] 0.4 Audyt ZIP bez wykonywania kodu oraz inwentarze SHA-256 dla dotychczasowych partii.
- [x] 0.5 Ustalić jednolity rejestr provenance: źródło, commit/revision, licencja, SHA-256, status per plik, decyzja integracyjna. **REGISTRY COMPLETENESS PASS:** 108 archiwów, 48 raportów per-file, jawne statusy `AVAILABLE`/`IRRECOVERABLE`/`UNVERIFIED`, kwarantanna oraz oddzielna bramka `--require-verified`. Pełna odzyskiwalność źródeł pozostaje osobnym, jawnie niezaliczonym warunkiem; brakujące oryginały nie są oznaczane jako odzyskane. [Dowody](docs/validation/provenance-0.5.md), [regresja 288/288](docs/validation/provenance-0.5-followup.md), [lista brakujących oryginałów](docs/validation/provenance-0.5-missing-sources.md).
- [x] 0.6 Dodać deterministyczny SBOM CycloneDX 1.5 i walidację NOTICE dla 37 przypiętych komponentów; bramka odrzuca brak licencji, wersji, atrybucji i dryf rejestru. Dowód: [provenance-0.6-sbom.md](docs/validation/provenance-0.6-sbom.md).
- [x] 0.7 Supply-chain: własny stos Omega — Omega Gradle, Omega Maven, Omega Google Maven, Omega Plugin Portal, content-addressed store, lockfile, checksum SHA-256/SHA-512, weryfikacja PGP z przypiętymi fingerprintami oraz reproducible-build fingerprint. **0.7a PASS; 0.7b PASS-SUPPLY-CHAIN** — 28 wpisów lockfile, 24 artefakty VERIFIED, 4 wpisy BOM VIRTUAL rozstrzygnięte do konkretnych artefaktów, strict gate `0 unresolved`. Rzeczywisty Android Gradle/SDK build pozostaje osobną bramką HIL `NOT_RUN`. [Dowód](docs/validation/omega-gradle-platform.md).
- [x] 0.7c Omega Toolchain: własny wrapper `gradlew`, przypięty Gradle 9.6.0, Eclipse Temurin JDK 21.0.13+2 oraz Android SDK API 37.0/Build Tools 37.0.0/CLI 17.0; walidacja SHA-256, oficjalnego SHA-1 Google, bezpieczna ekstrakcja i bootstrap offline-first. Lokalny bootstrap i `./gradlew --version` PASS. Pełny Android build pozostaje blokowany przez niedostępność sieci JVM do repozytoriów podczas HIL; nie oznaczono go jako PASS. [Dowód](docs/validation/omega-toolchain.md).
- [x] 0.7d Omega Connected Network: host-side fetch, checksumowany lokalny mirror Maven/Google Maven/Plugin Portal oraz wymuszony tryb `Gradle --offline`. Zastępuje `HIL_CONNECTED_NETWORK` stanem `OMEGA_CONNECTED_NETWORK`; JVM nie wymaga bezpośredniego dostępu do `dl.google.com`. Mirror PASS: 46 plików, 24 zweryfikowane artefakty. [Dowód](docs/validation/omega-toolchain.md).
- [x] 0.8 Omega Storage Policy: jawne limity pliku/całego checkoutu, klasy retencji `immutable`/`rebuildable`/`review`, rozdzielenie źródeł od cache/build/test/quarantine oraz fail-closed walidacja Git LFS dla dużych artefaktów. Audit aktualnego checkoutu: PASS. [Dowód](docs/validation/omega-storage-policy.md).

## 1. Repozytorium i architektura platformy

- [x] 1.1 Zdefiniować moduły Clean Architecture: domain, application/use-cases, data/adapters, platform, UI. [Dowód](docs/architecture/platform-1x.md)
- [x] 1.2 Zdefiniować stabilne kontrakty: `InferenceEngine`, `ModelRepository`, `AgentRuntime`, `ToolExecutor`, `MessagingProvider`, `ObjectStorage`. [Dowód](docs/architecture/platform-1x.md)
- [x] 1.3 Dodać wspólny model stanów UI: Idle, Loading, Success, Empty, Error, Cancelled, Offline.
- [x] 1.4 Dodać wspólny mechanizm błędów, retry policy, cancellation, timeout i idempotency keys.
- [x] 1.5 Dodać lokalną kolejkę operacji offline-first, synchronizację i jawne rozwiązywanie konfliktów.
- [x] 1.6 Dodać bezpieczne logowanie z redakcją tokenów, promptów, numerów telefonu i danych osobowych.
- [x] 1.7 Dodać metryki p50/p95/p99, pamięć, CPU/GPU, energię, temperaturę, sieć i klatki UI.
- [x] 1.8 Zbudować lokalny zestaw symulatorów: offline, timeout, 429, 5xx, przerwane pobieranie, brak miejsca, brak pamięci, konflikt i restart procesu.
- [x] 1.9 Ustalić test pyramid: unit, contract, integration, instrumentation, E2E; krytyczna logika 100% pokrycia.
- [x] 1.10 Dodać wewnętrzny skrypt walidacyjny i raport artefaktów; CI jest dodatkową kontrolą, nie jedynym źródłem prawdy.

## 2. Modele AI — GGUF, Hugging Face i inferencja lokalna

### 2.1 Katalog i pobieranie
- [x] 2.1.1 Rozpoznawanie repozytorium Hugging Face i przypinanie rewizji do pełnego commit SHA.
- [x] 2.1.2 Listowanie plików GGUF, rozmiaru i metadanych LFS.
- [x] 2.1.3 Pobieranie HTTPS przez WorkManager, wznowienie Range, retry i kontrola rozmiaru.
- [x] 2.1.4 Opcjonalny token Hugging Face szyfrowany przez Android Keystore.
- [x] 2.1.5 App-private model storage i walidacja ścieżek.
- [x] 2.1.6 `PASS-SIM`: testy katalogu/downloadera uruchomione w host-side reference implementation; Android Gradle/HIL pozostaje osobną bramką.
- [x] 2.1.7 `PASS-SIM`: ETag/If-Range, Range/206, restart po serwerze ignorującym Range oraz bounded retry.
- [x] 2.1.8 `PASS-SIM`: quota, bezpieczne usuwanie, czyszczenie osieroconych `.part` i odzyskiwanie stanu po restarcie.
- [x] 2.1.9 `PASS-SIM`: manifest per model z repo, pełnym revision SHA, plikiem, quantization, rozmiarem, SHA-256/LFS, licencją i czasem pobrania.
- [x] 2.1.10 `PASS-SIM`: jawna blokada gated/private HF bez akceptacji warunków i wymaganie tokenu dla repo prywatnego; brak obchodzenia dostępu.

### 2.2 Import lokalny
- [x] 2.2.1 `PASS-SIM`: import przez kontrakt Android Storage Access Framework (`GgufSafImporter`).
- [x] 2.2.2 `PASS-SIM`: staging do app-private storage, quota, kontrola rozmiaru i atomowa finalizacja.
- [x] 2.2.3 `PASS-SIM`: walidacja magic/version GGUF, rozmiaru i SHA-256 przed instalacją.
- [x] 2.2.4 `PASS-SIM`: odrzucenie symlink/path traversal, plików specjalnych, zmiany hasha i braku miejsca.
- [x] 2.2.5 `PASS-SIM`: kontrakt rozpoznania wersji GGUF i jawne odrzucanie niepoprawnego/nieobsługiwanego formatu.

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
- [ ] 5.8 Zdefiniować modele domenowe Conversation, Participant, Message, Attachment, MessageReceipt, Presence i CallSession; kontrakty nie mogą zależeć od Firebase/Agora.
- [ ] 5.9 Zbudować offline-first outbox w Room: idempotency key, serwerowy sequence ID, wersjonowanie/ETag, deduplikacja callbacków i deterministyczne rozwiązywanie konfliktów.
- [ ] 5.10 Zbudować reducer call-state: Idle, Ringing, Connecting, Active, Reconnecting, Ending, Ended, Failed, Cancelled; odtworzenie bezpiecznego snapshotu po restarcie UI.
- [ ] 5.11 Rozdzielić CallSignalingProvider od CallMediaProvider; przeprowadzić porównawczy POC WebRTC/RTC, w tym ABI, licencje, jakość, p95 opóźnień, zużycie baterii i fallback. Nie używać starego Agora SDK z archiwum jako produkcyjnej zależności.
- [ ] 5.12 Zaimplementować natywne Compose UI dla konwersacji, czatu, profilu uczestnika, załączników i rozmowy; Flutter Skype Clone pozostaje wyłącznie referencją UX.
- [ ] 5.13 Dodać ochronę antyspamową, blokowanie/zgłaszanie, opt-in, rate limits, retencję, export/delete i redakcję numerów/treści w logach.
- [ ] 5.14 Dopuszczać integrację numerów wyłącznie dla numerów własnych lub legalnie kontrolowanych przez użytkownika; zakazać publicznych współdzielonych inboxów OTP, automatyzacji pozyskiwania jednorazowych numerów i omijania weryfikacji platform.
- [ ] 5.15 Rozdzielić E.164/PhoneNumberMetadata od PhoneIdentity; sam numer nie jest dowodem tożsamości ani własności konta.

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
- [ ] 8.9 Każdy etap APK przechodzi własne bramki i regresję inkrementalnie; nie odkładać budowy aplikacji do końca roadmapy. Pełne wydanie następuje dopiero po zamknięciu wszystkich wymaganych bramek.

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

## 11. Batch 003 — komunikacja, numeracja i dodatkowe repozytoria

- [x] 11.1 Zindeksować 10 przesłanych ZIP; wszystkie przeszły CRC i preflight ścieżek (0 traversal, symlinków, szyfrowania, plików specjalnych, kolizji casefold i podejrzanych ratio kompresji). Dwa archiwa są dokładnymi duplikatami Batch 002 (ion-intl-tel-input i dCache), więc nie tworzą kolejnych kopii.
- [x] 11.2 Dopisać 8 unikalnych archiwów do `source-archives/archive-manifest.json` z SHA-256, rozmiarami, liczbą wpisów, statusem i decyzją per archiwum.
- [x] 11.3 Przeanalizować OnlineSimBot: identyfikacja publicznych numerów i współdzielonego inboxu, token-shaped artefact, ryzyka prywatności i obchodzenia zabezpieczeń; projekt pozostaje w kwarantannie.
- [x] 11.4 Przeanalizować VirtualPhoneNumber i High-Delivery Non-VoIP: brak implementacji dostawcy; odrzucić publiczne skrzynki OTP i twierdzenia marketingowe bez weryfikacji.
- [x] 11.5 Zidentyfikować dodatkowe repozytorium Skype-Clone (Flutter/Firebase/Agora, MIT) i ocenić jego wykorzystanie wyłącznie jako referencji UX; nie przenosić konfiguracji Firebase, APK ani starych zależności.
- [x] 11.6 Przeanalizować skypeopensource2: reverse-engineered legacy Skype 5.5, brak licencji i binaria; utrzymać w kwarantannie.
- [x] 11.7 Rozdzielić licencje skype-docs i OfficeDocs (dokumentacja CC BY 4.0, kod MIT zgodnie z README) oraz zachować wymagania atrybucji.
- [x] 11.8 Ocenić Skype4Py: BSD-style, Python 2.x i legacy desktop IPC; nie używać w Android.
- [x] 11.9 Zweryfikować status usług Skype w źródłach Microsoft: Skype Consumer wycofany 5 maja 2025 r., Skype Number zakończył subskrypcje w maju 2026 r., Skype for Business Online wycofany 31 lipca 2021 r. Nie projektować interoperacyjności z dawną siecią Skype Consumer.
- [ ] 11.10 Zrealizować COM-01: kontrakty domenowe Conversation/Message/Receipt/Presence/Call/PhoneIdentity z 100% pokryciem krytycznych reguł.
- [ ] 11.11 Zrealizować COM-02: offline outbox, idempotency, sequence ID, konflikty i symulacje utraty łączności.
- [ ] 11.12 Zrealizować COM-03: natywne Compose UI; nie tworzyć drugiego Flutter application shell.
- [ ] 11.13 Zrealizować COM-04/05: call state machine i porównawczy RTC POC; testy audio focus, Bluetooth routing, permissions, foreground service, reconnect i OOM.
- [ ] 11.14 Zrealizować COM-06/07/08: SMS adapter dla legalnie kontrolowanych numerów, E.164 metadata, anti-spam, privacy, retention i Blue Team.
- [ ] 11.15 Dokończyć per-file review nowych archiwów i ustawić status każdego pliku: IMPROVED, PRESERVED, QUARANTINED, REVIEWED_NO_CHANGE lub PENDING. Sama inwentaryzacja ZIP nie zamyka tej bramki.

### Kryteria akceptacji Batch 003

- Każde z 8 unikalnych archiwów ma SHA-256, pochodzenie, licencję/niepewność licencyjną, decyzję i zakres dalszego przeglądu.
- Żaden token, cudza konfiguracja Firebase, APK ani niezweryfikowane binarium nie trafia do produkcyjnej konfiguracji Chat+.
- Publiczne współdzielone SMS inboxy/OTP i automatyzacja obchodzenia weryfikacji nie są częścią produktu.
- Funkcje czatu/calli są implementowane na natywnych kontraktach Chat+, a nie przez mechaniczne skopiowanie starego Flutter clone.
- Każda bramka COM ma testy unit/contract/integration/E2E i pomiary wydajności; status PASS dopiero po ich uruchomieniu.

## 12. Batch 004 — mobile control, GameDev agents, network lab i security tools

- [x] 12.1 Zindeksować 10 unikalnych ZIP; CRC 10/10 PASS i preflight bezpieczeństwa ścieżek bez wykrytych traversal, symlinków, szyfrowania, plików specjalnych, kolizji NFC/casefold ani ratio kompresji >500:1.
- [x] 12.2 Wygenerować SHA-256 dla 1 272 plików regularnych; 1 221 pozostaje PENDING, więc fingerprint nie jest równoznaczny z audytem zawartości.
- [x] 12.3 Porównać Awesome GameDev Agent 1.0.2 i 1.1.0: 120→133 plików SKILL.md, 31 nowych ścieżek, 8 zmienionych plików wspólnych, zero plików wyłącznie w starej wersji.
- [x] 12.4 Przejrzeć wybrane dokumenty, manifesty, źródła krytyczne i instalatory; sklasyfikować 35 REVIEWED_NO_CHANGE, 6 PRESERVED i 10 QUARANTINED.
- [ ] 12.5 Dokończyć per-file review pozostałych 1 221 plików, w tym zależności, licencje, telemetrię, zapis plików, granice procesu i testy; nie deklarować ukończenia na podstawie hashy.
- [ ] 12.6 Zaprojektować i przetestować ograniczony DeviceAutomationPort inspirowany Mobile MCP; explicit device ID, zgoda użytkownika, allowlist akcji, audit log, brak implicit root i brak zdalnej floty bez opt-in.
- [ ] 12.7 Opracować oddzielny plan MINI-MOBILE-7 software-only lab; host Linux, Open5GS/UERANSIM, symulacje i testy. Fizyczny RAN/RF pozostaje zablokowany do weryfikacji UKE, urządzeń i USIM.
- [ ] 12.8 Ocenić OpenHack jako odrębny, izolowany runner wyłącznie dla własnych lub pisemnie autoryzowanych celów; sprawdzić AGPL-3.0, sandbox, egress proxy i human approval.
- [ ] 12.9 Wybrać bezpieczne wzorce z Chatbot web template do natywnych modułów Compose; bez łączenia Next.js/Vercel jako obowiązkowej bazy Chat+.
- [ ] 12.10 Trzymać TermuxToNethunter, router-scan rs-module i SearchSploit installer w kwarantannie; rozpatrywać wyłącznie bezpieczne, read-only adaptery danych, bez root/credential lists/uruchamiania exploitów.
- [ ] 12.11 Po zakończeniu intake utworzyć mapę ekosystemu: warstwy, moduły, granice zaufania, wspólne kontrakty, zależności i kolejność wdrożenia.
- [ ] 12.12 Rozpocząć budowę zintegrowanego ekosystemu dopiero po jawnym sygnale użytkownika, że przesyłanie źródeł jest zakończone.

### Kryteria akceptacji Batch 004

- Każde archiwum ma SHA-256, CRC, pochodzenie, znaną/nieznaną licencję i decyzję.
- Żaden niezaufany instalator, root script, proprietary binary, router credential list ani exploit payload nie trafia do Chat+.
- Device automation ma jawny zakres, consent, device ID, allowlist i testy próby przekroczenia zakresu.
- Prywatna sieć ma odrębną bramkę sprzętową/prawną; software-only simulator nie jest dowodem fizycznego RAN.
- OpenHack nie wykonuje testów poza zakresem pisemnej autoryzacji i odizolowanym runnerem.
- Cały per-file review i testy muszą zostać ukończone przed zmianą statusu PENDING na PASS.

## 13. Batch 005 — DGX/OMEGA-X, game-development systems, MCP and security research

- [x] 13.1 Zindeksować 10 ZIP; CRC 10/10 PASS, 65 492 wpisy, 55 709 plików regularnych, 956 182 605 bajtów po rozpakowaniu.
- [x] 13.2 Wygenerować SHA-256 dla każdego z 55 709 plików; fingerprint nie zastępuje przeglądu źródła.
- [x] 13.3 Wykonać preflight: brak traversal/ścieżek bezwzględnych, encrypted/special entries, kolizji NFC/casefold i ratio >500:1; wykryć 11 symlinków.
- [x] 13.4 Odczytać selektywnie README, licencje, roadmapy i granice bezpieczeństwa; zaklasyfikować archiwa.
- [ ] 13.5 Dokończyć przegląd per-file dla 55 709 plików, zależności, assetów, skryptów, prompt injection, sekretów i licencji.
- [ ] 13.6 Rozstrzygnąć symlinki Walker (1) i WASD-Engine (10) przed bezpieczną inspekcją; bez generic extraction.
- [ ] 13.7 Zmapować 15 tomów DGX/OMEGA-X na istniejące repozytoria, dokładne piny, implementacje, testy i dowody; oddzielić SIMULATED od HARDWARE_VERIFIED.
- [ ] 13.8 Porównać GameFactory-3A, OpenGame, Walker, Everything Game Dev Code, Awesome GameDev Skills i poprzednie pakiety; wybrać kontrakty i unikać dublowania runtime.
- [ ] 13.9 Potwierdzić prawa do AETHER-FORGE (proprietary/all rights reserved) przed kopiowaniem lub redystrybucją.
- [ ] 13.10 Zachować CVE-2022-27255 i StrykerOSS jako materiały defensywne; bez wykonywania exploitów, aktywnych skanów i włączania ofensywnych narzędzi do agenta.
- [ ] 13.11 Opracować wspólną mapę modułów i granic zaufania po zakończeniu intake wszystkich partii.

### Kryteria akceptacji Batch 005

- Wszystkie 55 709 plików ma stabilny SHA-256 i ścieżkę źródłową.
- Symlinki są rozwiązywane bez podążania poza korzeń archiwum.
- Licencje copyleft/proprietary i third-party assets mają oddzielne decyzje prawne.
- Żaden exploit, root installer ani model-generated command runner nie trafia do Chat+ bez osobnego sandboxa i jawnej autoryzacji.
- DGX B200 i OMEGA-X nie są oznaczane jako wdrożone bez dowodów z fizycznego sprzętu i dokładnych checkpoint digests.

## Załączniki i rejestry

- [Audyt integracji batch 002](docs/integrations/batch-002-architecture-assessment.md)
- [Inwentarz ZIP batch 002](docs/integrations/batch-002-archive-inventory.json)
- [Audyt komunikacji i repozytoriów batch 003](docs/integrations/batch-003-communication-assessment.md)
- [Audyt zewnętrznych narzędzi batch 001](docs/integrations/external-tool-assessment.md)
- [Rejestr plik-po-pliku](docs/integrations/per-file-work-log.md)
- [GGUF i Hugging Face](docs/models/gguf-huggingface.md)
- [Audyt zasobów CVR](docs/apkm/base-open-values-cvr-audit.md)



## 14. Batch 006 — local AI, episodic memory, neuro-models and security labs

- [x] 14.1 Przyjęto 8 archiwów; CRC 8/8 PASS.
- [x] 14.2 Preflight ZIP: brak traversal, ścieżek absolutnych, symlinków, szyfrowania, plików specjalnych i kolizji NFC/casefold.
- [x] 14.3 Utworzono fingerprint SHA-256 dla 6 966 plików regularnych.
- [x] 14.4 Selektywnie odczytano README, licencje i manifesty pakietów; sporządzono klasyfikację ryzyka.
- [ ] 14.5 Pełny przegląd 6 966 plików per-file.
- [ ] 14.6 Atomic Chat: audyt pobierania binariów, pluginów, silników inferencji, RAG i SBOM.
- [ ] 14.7 Episodic Memory: audyt hooków, MCP, transkryptów, retencji, redakcji sekretów i usuwania danych.
- [ ] 14.8 Pentest Labs: testy izolacji, egress, TTL, limitów zasobów i sprzątania kontenerów.
- [ ] 14.9 Heretic: ocena AGPL, benchmarków i regresji bezpieczeństwa.
- [ ] 14.10 PocketPentester/CPTS: weryfikacja praw i izolacja; brak integracji ofensywnego runtime.
- [ ] 14.11 Universal Brain: osobna ocena domeny neurodanych; wagi CC BY-NC nie są zatwierdzone do komercyjnego użycia.
- [ ] 14.12 Integracja źródeł dopiero po sygnale „to już wszystko”.

Raport: `docs/integrations/batch-006-ecosystem-assessment.md`.


## 15. Batch 007 — chat UI, liquid neural networks, Blackwell and gaming

- [x] 15.1 Przyjęto 10 archiwów; CRC 10/10 PASS.
- [x] 15.2 Preflight ZIP: brak traversal, ścieżek absolutnych, symlinków, szyfrowania, plików specjalnych i kolizji NFC/casefold.
- [x] 15.3 Fingerprint SHA-256 dla 1 851 plików regularnych.
- [x] 15.4 Selektywny przegląd README, LICENSE, NOTICE i metadanych pakietów.
- [ ] 15.5 Pełny review 1 851 plików per-file.
- [ ] 15.6 Senacula: audyt MCP stdio, kolejki zadań, pobierania modeli, hash pinning i praw do third-party assets.
- [ ] 15.7 Chat UI: ustalić prawa/licencję, audyt ML Intern, Slack, MCP, sesji i sandboxów; nie kopiować hurtowo.
- [ ] 15.8 Liquid AI docs: selekcja notebooków i atrybucja CC BY-SA 4.0; sandbox runnerów GPU.
- [ ] 15.9 LNNrs: wyjaśnić MIT/GPL-3.0 conflict przed jakimkolwiek użyciem.
- [ ] 15.10 CfC/NCPS: benchmark numeryczny, temporalny i runtime; oddzielić legacy TF1.
- [ ] 15.11 KubeRay/Terraform: audyt RBAC, sekretów, egress, kosztów, cloud-init i infrastruktury.
- [ ] 15.12 Speculative decoding: powtarzalny benchmark baseline/draft-target z TTFT/TPOT/E2E/acceptance/throughput.
- [ ] 15.13 Serverless Gaming Agent: walidacja, auth, limity, timeouty i pełne testy.
- [ ] 15.14 Integracja źródeł dopiero po sygnale „to już wszystko”.

Raport: `docs/integrations/batch-007-ecosystem-assessment.md`.


## 16. Batch 008 — PAULA X and Zenoh

- [x] 16.1 Zarejestrowano 10 zgłoszeń; 9 ZIP dostępnych; CRC 9/9 PASS.
- [x] 16.2 Rozpoznano 3 nowe unikalne źródła i 6 dokładnych duplikatów Batch 007.
- [x] 16.3 Fingerprint SHA-256 dla 3 307 plików regularnych z dostępnych ZIP.
- [x] 16.4 Selektywnie przeanalizowano dokumentację, licencje i deklaracje testów PAULA oraz Zenoh.
- [ ] 16.5 Pełny review per-file 1 688 plików nowych archiwów.
- [x] 16.6 Porównano PAULA.zip z pakietem produkcyjnym: 387 wspólnych ścieżek, 381 identycznych plików, 6 zmian; manifest SHA pakietu 487/487 PASS. Provenance SHA nadal niezgodne.
- [x] 16.7 Uruchomiono wybrane suite Assurance, fuzz, matrix, tools, hardening, manifest i release gate; wynik po poprawkach 0001+0002: 50/50 PASS. Pełny test discovery nadal nieukończony — timeout w teście Java/Swift.
- [ ] 16.8 Zweryfikować prawa do aktywów głosowych, publikacji, wag i opcjonalnych extras.
- [ ] 16.9 Zenoh: kontrolowana obsługa symlinków, public API, TLS/auth/ACL, reconnect, offline queue i backpressure.
- [ ] 16.10 Pozyskać brakujący speculative-decoding ZIP lub wyłączyć z zakresu tej partii.
- [ ] 16.11 Integracja dopiero po sygnale „to już wszystko”.

Raport: docs/integrations/batch-008-ecosystem-assessment.md.


## 17. Batch 008 — PAULA X and transport hardening

- [x] 17.1 PAULA source subtree and production package compared: 387 common paths, 381 byte-identical, six changed, one source-only, 101 production-only.
- [x] 17.2 Production package SHA manifest verified: 487/487 payload files match.
- [x] 17.3 Identified archive-provenance mismatch between source_provenance.json and the supplied PAULA.zip SHA-256.
- [x] 17.4 Reproduced and patched SQLite constructor cleanup failure masking.
- [x] 17.5 Reproduced and patched overly broad SQLite WAL/SHM permissions; require owner-only 0600 on POSIX.
- [x] 17.6 Aligned exported PAULA version with pyproject metadata (4.9.0a1).
- [x] 17.7 Selected PAULA tests and release checks after patches 0001+0002: 50/50 PASS on clean temporary extraction; compileall PASS.
- [ ] 17.8 Full PAULA test suite; previous full discovery exceeded execution window in Java/Swift backend compilation.
- [x] 17.9 Added authenticated expired-envelope dead-letter patch with audit event; expired envelopes are never sent to the handler. Patch tested on temporary package; upstream deployment remains separate.
- [ ] 17.10 Resolve PAULA archive provenance mismatch and separate audio/voice/model asset rights.
- [x] 17.11 Added transport-neutral Kotlin domain port: bounded payload, tenant and topic validation, TTL, retry class, delivery receipts and close result.
- [x] 17.12 Added deterministic fake transport tests: 8/8 pass under kotlinc 1.9.0/JDK 21 using local JUnit API shim.
- [x] 17.13 Reviewed Zenoh minSdk and upstream close lifecycle issue; documented release and configuration gates.
- [ ] 17.14 Add actual Zenoh adapter only after a release including the close fix and an explicit minSdk 26/30 strategy.
- [ ] 17.15 Android Gradle/JUnit and instrumentation tests on real devices, including Wi-Fi/hotspot transitions and native close timeout.
- [ ] 17.16 Full review per-file across all 1,688 new unique source files.
- [ ] 17.17 Product integration after all user source batches are supplied.

Report: `docs/integrations/batch-008-technical-review.md`.


## 18. Production Agents — Cinema Studio i Game Builder

- [x] 18.1 Dodać wspólny kontrakt `ProductionOrchestrator` dla produkcji filmu i gry.
- [x] 18.2 Dodać katalog ról Cinema Studio: scenariusz, storyboard, avatar/video, audio, montaż, VFX, color grading, QA i release.
- [x] 18.3 Dodać katalog ról Game Buildera: director, narrative, systems, level, engine, gameplay, audio, playtest, performance, accessibility, QA i release.
- [x] 18.4 Dodać zależności, statusy zadań, artefakty i bramki HITL.
- [x] 18.5 Ustalić limit klipu video do 30 sekund i montaż filmu do 7200 sekund.
- [x] 18.6 Dodać testy kontraktu 9/9 lokalnie.
- [x] 18.7 Podpiąć wykonawców do istniejącego `AgentRuntime`; dodać adapter MCP i bramkę fail-closed dla błędów narzędzi.
- [x] 18.7a Dodać testy adaptera: 6/6 nowych, 15/15 łącznie dla kontraktów produkcyjnych.
- [ ] 18.7b Podłączyć konkretny transport/serwery `OMEGA-MCP-Server` po potwierdzeniu ich aktualnego kontraktu.
- [ ] 18.8 Dodać manifesty assetów, provenance, checkpointy i recovery renderu.
- [ ] 18.9 Podpiąć rzeczywiste generatory avatarów/video, audio, VFX i renderery.
- [ ] 18.10 Wykonać testy Android/desktop/GPU/HIL oraz pełny render demonstracyjny.

Raport: [Production Agents](docs/PRODUCTION-AGENTS.md).

## 19. Master Production Platform — Photo Studio, Cinema Studio i Game Factory

Cel: jedna spójna platforma agentowa w Chat+, która planuje, wykonuje, weryfikuje i wersjonuje produkcję obrazu, filmu oraz gry. Repozytoria pozostają osobnymi projektami; połączenie odbywa się przez kontrakty, adaptery MCP, manifesty artefaktów i jawny provenance.

### 19.1 Wspólny rdzeń produkcyjny
- [ ] 19.1.1 Wersjonowany ProductionProjectManifest dla filmu, zdjęcia i gry.
- [ ] 19.1.2 AssetRegistry: identyfikator, typ, format, hash, źródło, licencja, autor, zależności, wersja i status walidacji.
- [ ] 19.1.3 Immutable provenance dla promptu, modelu, parametrów, wejść, wyjść i operatora/agenta.
- [ ] 19.1.4 Checkpointy jobów, wznowienie po awarii, retry z idempotencją i recovery bez ponownego generowania zatwierdzonych artefaktów.
- [ ] 19.1.5 Statusy DRAFT, READY, RUNNING, REVIEW, APPROVED, REJECTED, FAILED, RECOVERABLE i RELEASED.
- [ ] 19.1.6 Budżety czasu, pamięci, GPU/NPU, dysku i kosztu BYOK.
- [ ] 19.1.7 Audyt bezpieczeństwa: sekrety, egress, prywatne aktywa, zgody człowieka i blokada nieautoryzowanej publikacji.
Kryterium: migracja manifestu, odtwarzanie stanu po przerwaniu i test idempotencji muszą przejść deterministycznie.

### 19.2 Professional Photo Studio
- [ ] 19.2.1 Import RAW/JPEG/PNG/TIFF/WebP z zachowaniem metadanych i hashy.
- [ ] 19.2.2 Edycja niedestrukcyjna: ekspozycja, balans bieli, krzywe, HSL, grading, maski, warstwy, blend modes i historia zmian.
- [ ] 19.2.3 Retusz: selekcja obiektów, usuwanie elementów, rekonstrukcja tła, skóra, włosy, odbicia i perspektywa.
- [ ] 19.2.4 Generowanie oraz edycja obrazu z zachowaniem tożsamości, pozy, oświetlenia i spójności serii.
- [ ] 19.2.5 Batch processing i automatyczny dobór presetów przez agenta.
- [ ] 19.2.6 Kontrola jakości: rozdzielczość, artefakty, clipping, banding, profil kolorów i eksport do druku/web/social.
- [ ] 19.2.7 UI projektu: canvas, timeline zmian, porównanie przed/po, maski, wersje i akceptacja człowieka.
Kryterium: każda edycja musi być odwracalna, reprodukowalna z manifestu i możliwa do zatwierdzenia przed eksportem.

### 19.3 Professional Cinema Studio — preprodukcja
- [ ] 19.3.1 Brief → bible projektu: temat, gatunek, ton, odbiorcy, ograniczenia i budżet.
- [ ] 19.3.2 Scenariusz z wersjonowaniem scen, ujęć, dialogów, rekwizytów, lokacji i ciągłości.
- [ ] 19.3.3 Storyboard, shot-list, plan kamery, światła, obiektywu, ruchu i osi montażowej.
- [ ] 19.3.4 Character Bible: wygląd, głos, osobowość, kostium, emocje, relacje i identyfikator tożsamości.
- [ ] 19.3.5 Location Bible: geometria, oświetlenie, pora dnia, pogoda, rekwizyty i ciągłość.
- [ ] 19.3.6 Automatyczne wykrywanie sprzeczności scenariusza, storyboardu, postaci i timeline'u.
Kryterium: plan filmu musi być kompletny przed odblokowaniem generacji klipów.

### 19.4 Cinema Studio — generacja avatarów i klipów
- [ ] 19.4.1 Avatar Director: twarz, ciało, ubiór, głos, mimika i ruch.
- [ ] 19.4.2 Generowanie klipów o długości maksymalnie 30 sekund.
- [ ] 19.4.3 Kontrola referencji: postać, lokacja, rekwizyt, kamera i styl.
- [ ] 19.4.4 Lip-sync, facial animation, body motion, dialog i ambient.
- [ ] 19.4.5 Warianty ujęć z porównaniem jakości i wyborem człowieka.
- [ ] 19.4.6 Walidacja klipu: długość, FPS, rozdzielczość, audio, ciągłość tożsamości i integralność pliku.
- [ ] 19.4.7 Kolejkowanie generacji, retry, cache i wznowienie po awarii.
- [ ] 19.4.8 Źródło modelu, prompt, parametry i prawa do aktywów w provenance.
Kryterium: żaden klip bez kompletnego manifestu nie może trafić do montażu.

### 19.5 Cinema Studio — postprodukcja i film do 2 godzin
- [ ] 19.5.1 Timeline z klipami, dialogiem, muzyką, SFX, napisami, przejściami i wersjami.
- [ ] 19.5.2 Automatyczny montaż według scenariusza z ręczną korektą.
- [ ] 19.5.3 Continuity checker: twarz, kostium, lokacja, rekwizyty, czas, kierunek ruchu i dialog.
- [ ] 19.5.4 Audio postproduction: czyszczenie, miks, dubbing, muzyka, normalizacja i eksport wielościeżkowy.
- [ ] 19.5.5 VFX/compositing, color grading, napisy i lokalizacja.
- [ ] 19.5.6 Render segmentowany z checkpointami i wznowieniem.
- [ ] 19.5.7 Film końcowy do 7200 sekund z walidacją wszystkich segmentów.
- [ ] 19.5.8 Eksport master, proxy, trailer, short clips i paczki archiwalnej.
- [ ] 19.5.9 Cinema QA i Release Manager jako obowiązkowe bramki końcowe.
Kryterium: każdy segment, ścieżka i wybór montażowy musi być odtwarzalny z manifestu.

### 19.6 Game Factory — pełna produkcja gry
- [ ] 19.6.1 Game Bible, core loop, mechaniki, ekonomia, narracja i kryteria ukończenia.
- [ ] 19.6.2 Graf świata, postaci, questów, dialogów i konsekwencji.
- [ ] 19.6.3 Generacja assetów 2D/3D, materiałów, animacji, VFX, audio i UI z rejestrem wersji.
- [ ] 19.6.4 Adaptery Godot, Unity, Unreal oraz neutralny eksport projektu.
- [ ] 19.6.5 Gameplay Programmer, NPC AI, Level Designer, Technical Artist i Build Engineer.
- [ ] 19.6.6 Testy scen, gameplayu, assetów, save/load, wydajności i kompatybilności.
- [ ] 19.6.7 Playtest Agent z raportem reprodukowalnych błędów.
- [ ] 19.6.8 Performance, Accessibility, QA i Release jako bramki.
- [ ] 19.6.9 Eksport buildów desktop/mobile/web oraz paczki offline.
Kryterium: RELEASED dopiero po działającym buildzie, regresji i raporcie QA.

### 19.7 Zespół agentów i nadzór
- [ ] 19.7.1 Showrunner/Game Director jako agent nadrzędny.
- [ ] 19.7.2 Planner rozdzielający zadania według kompetencji i zasobów.
- [ ] 19.7.3 Agenci obrazu, video, audio, VFX, montażu, kodu, assetów, testów i publikacji.
- [ ] 19.7.4 Supervisor wykrywający pętle, konflikty i regresje.
- [ ] 19.7.5 Human-in-the-loop przy fabule, tożsamości, publikacji, kosztach i materiałach wrażliwych.
- [ ] 19.7.6 Pamięć projektu przez Omnitemporal-memory oraz indeks wiedzy przez Knowledge-projects.
- [ ] 19.7.7 Dynamiczny routing modeli lokalnych i BYOK z limitem kosztów.

### 19.8 Integracja naszych repozytoriów
- [ ] 19.8.1 Omega-Atomic-Chat, Omega-Chat, paulaai2 — UI, rozmowa, głos i persony.
- [ ] 19.8.2 OMEGA-MCP-Server, ocaf-runtime, Server — narzędzia, orkiestracja, wykonanie i izolacja.
- [ ] 19.8.3 Omnitemporal-memory, Digital-Life, Super-Brain — pamięć, planowanie, agenci i ciągłość.
- [ ] 19.8.4 Knowledge-projects, AI-New, Projekt-ALETHEIA-AI- — modele, wiedza, routing i badania.
- [ ] 19.8.5 Art-Mat-Engine-, Matematyka, New-Math-Engine, Problemy-milenijne — narzędzia formalne i proceduralne.
- [ ] 19.8.6 Ai-game-factory, ai-game-builder, Genesis, OMEGA-Fusion — produkcja gier, silniki, światy i eksport.
- [ ] 19.8.7 Sms-gateway — powiadomienia, workflow i komunikacja.
- [ ] 19.8.8 Każda integracja przez jawny kontrakt, test adaptera, provenance i regresję; bez kopiowania całych repozytoriów.

### 19.9 Testy i bramki ukończenia
- [ ] 19.9.1 Unit/integration/E2E dla każdego kontraktu.
- [ ] 19.9.2 Awarie: timeout, utrata sieci, brak GPU, brak dysku, przerwany render, uszkodzony asset i konflikt wersji.
- [ ] 19.9.3 Testy obciążeniowe kolejki produkcyjnej i współbieżności.
- [ ] 19.9.4 PASS-SIM dla środowiska deterministycznego.
- [ ] 19.9.5 PASS-HIL dla Androida, desktopu, GPU i realnych silników.
- [ ] 19.9.6 Pełny render filmu demonstracyjnego i pełny build gry.
- [ ] 19.9.7 Raport z hashami artefaktów, logami, metrykami p50/p95/p99, pamięcią, CPU/GPU i ograniczeniami.

## 20. Korekta kolejności — Mobile-First / APK od początku

Poprzednia kolejność, w której APK pojawiało się dopiero na końcu, zostaje unieważniona. Aplikacja natywna Android jest produktem głównym i rozwija się od pierwszego etapu. Backend, agenci, Photo Studio, Cinema Studio i Game Factory muszą mieć działający punkt wejścia w aplikacji oraz testowalny kontrakt mobilny.

### 20.1 Etap zerowy — działająca baza APK
- [ ] 20.1.1 Ustalić natywny projekt Android Kotlin/Compose jako główny klient Chat+.
- [ ] 20.1.2 Uruchomić pusty, ale produkcyjnie skonfigurowany build debug/release na emulatorze.
- [ ] 20.1.3 Dodać nawigację: Chat, Projekty, Photo Studio, Cinema Studio, Game Factory, Agenci, Ustawienia.
- [ ] 20.1.4 Dodać lokalny Project Store, kolejkę zadań, statusy i obsługę błędów offline.
- [ ] 20.1.5 Dodać kontrakt API/MCP oraz wersjonowanie kompatybilności klient-serwer.
Kryterium: pierwszy APK uruchamia się i przechodzi smoke test na emulatorze; status PASS-HIL dopiero po teście na urządzeniu.

### 20.2 Rdzeń mobilny równolegle z backendem
- [ ] 20.2.1 Połączyć APK z ProductionOrchestrator i AgentRuntime.
- [ ] 20.2.2 Dodać ekran planu produkcji, graf zależności, READY/RUNNING/REVIEW/REJECTED/DONE.
- [ ] 20.2.3 Dodać podgląd logów, artefaktów, provenance i checkpointów.
- [ ] 20.2.4 Dodać bezpieczne potwierdzenia człowieka dla generacji, kosztów i publikacji.
- [ ] 20.2.5 Każdy commit backendu musi mieć test klienta mobilnego lub jawny powód braku.
Kryterium: użytkownik może utworzyć projekt i przeprowadzić deterministyczny job od APK do REVIEW.

### 20.3 Photo Studio jako pierwszy kompletny moduł mobilny
- [ ] 20.3.1 Import z aparatu, galerii, plików i udostępniania systemowego.
- [ ] 20.3.2 Canvas, warstwy, maski, historia i podgląd przed/po.
- [ ] 20.3.3 Niedestrukcyjna edycja i zapis manifestu.
- [ ] 20.3.4 Kolejka generowania/edycji z widocznym postępem i wznowieniem.
- [ ] 20.3.5 Eksport obrazu i synchronizacja z AssetRegistry.
- [ ] 20.3.6 Testy Compose, testy integracyjne oraz emulator/HIL.
Kryterium: działający APK Photo Studio przed rozpoczęciem pełnego Cinema Studio.

### 20.4 Cinema Studio rozwijane przy każdym podsystemie
- [ ] 20.4.1 Ekran briefu, scenariusza, Character Bible i Location Bible.
- [ ] 20.4.2 Storyboard i shot-list z edycją mobilną.
- [ ] 20.4.3 Kolejka klipów avatar/video do 30 sekund.
- [ ] 20.4.4 Podgląd, odrzucenie, akceptacja i wersjonowanie klipów.
- [ ] 20.4.5 Timeline montażowy z segmentami, audio, napisami i VFX.
- [ ] 20.4.6 Render segmentowany i podgląd filmu do 7200 sekund.
- [ ] 20.4.7 Export master/proxy/trailer oraz release gate w APK.
Kryterium: każda funkcja backendowa Cinema Studio jest dostępna w APK przed przejściem do następnej funkcji.

### 20.5 Game Factory w aplikacji mobilnej
- [ ] 20.5.1 Ekran Game Bible, świata, postaci, questów i grafu narracji.
- [ ] 20.5.2 Zarządzanie generacją assetów i wersjami.
- [ ] 20.5.3 Sterowanie agentami silnika i kolejką buildów.
- [ ] 20.5.4 Podgląd scen, logów, testów i raportów playtestu.
- [ ] 20.5.5 Pobieranie/export projektu na desktop oraz paczki offline.
- [ ] 20.5.6 Mobilne bramki QA, Performance, Accessibility i Release.
Kryterium: z APK można zainicjować projekt gry, obserwować agentów i odebrać zweryfikowany build/artifact.

### 20.6 Integracja repozytoriów — kontrakty mobilne
- [ ] 20.6.1 Każde repozytorium z sekcji 19.8 dostaje adapter lub klient kontraktu.
- [ ] 20.6.2 Omega-Chat/paulaai2: warstwa rozmowy, głosu i person.
- [ ] 20.6.3 OMEGA-MCP-Server/ocaf-runtime/Server: wykonanie zadań i narzędzi.
- [ ] 20.6.4 Omnitemporal-memory/Digital-Life/Super-Brain: pamięć i planowanie.
- [ ] 20.6.5 Knowledge-projects/AI-New/ALETHEIA: modele, wiedza i routing.
- [ ] 20.6.6 Game Builder/Genesis/OMEGA-Fusion: assety, silniki i buildy.
- [ ] 20.6.7 Każdy adapter ma test PASS-SIM i późniejszy test Android/HIL.

### 20.7 Wymóg APK dla wszystkich kolejnych etapów
- [ ] Żaden etap 19.x nie może być oznaczony jako ukończony wyłącznie testem backendowym.
- [ ] Każdy etap musi dostarczyć: kod, testy, ekran/akcję w APK, log dowodu i artefakt builda.
- [ ] APK może być rozwijane inkrementalnie; nie wolno odkładać integracji mobilnej do końca.
- [ ] Brak emulatora lub urządzenia oznacza NOT RUN/PASS-SIM, nigdy PASS-HIL.

### 20.8 Kolejność nadrzędna
1. APK baza + smoke test.
2. ProductionOrchestrator/AgentRuntime + ekran projektów i agentów.
3. Photo Studio z działającym edytorem.
4. Cinema Studio: brief → klip 30 s → timeline → segment renderu.
5. Cinema Studio: audio/VFX/QA → film do 7200 s.
6. Game Factory: projekt → assety → agentów → build.
7. Integracje wszystkich repozytoriów przez adaptery.
8. Emulator, Android HIL, desktop/GPU HIL, pełny film i pełny build gry.

Ta sekcja 20 zastępuje wcześniejszą kolejność realizacji. APK nie jest etapem końcowym — jest testowany i rozwijany na każdym etapie.
