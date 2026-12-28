# Batch 008 — PAULA X, Zenoh i duplikaty

## Zakres i integralność
- Przesłano 10 pozycji; 9 archiwów ZIP było dostępnych do odczytu, 1 ścieżka nie była dostępna.
- Dostępne ZIP: CRC 9/9 PASS; 3 nowe unikalne archiwa, 6 dokładnych duplikatów SHA-256 z Batch 007.
- Dla 9 dostępnych ZIP: 3 911 wpisów, 3 307 plików regularnych, 105 893 938 B archiwów, 105 129 966 B skompresowanych danych, 134 784 692 B po rozpakowaniu.
- Nowe unikalne źródła: 1 964 wpisy, 1 688 plików, 54 935 080 B archiwów, 54 538 952 B skompresowanych danych, 74 508 339 B po rozpakowaniu.
- Fingerprint SHA-256 wygenerowano dla wszystkich 3 307 plików z dostępnych uploadów. Duplikaty nie zostały powielone w kanonicznym rejestrze.
- Zenoh zawiera 2 symlinki; preflight ma status WARN. Nie rozpakowano i nie uruchomiono kodu.

## Nowe archiwa
| Archiwum | Pliki | Rozmiar | SHA-256 | Licencja |
|---|---:|---:|---|---|
| PAULA.zip | 401 | 20 981 402 B | 75560283fe0366521eb3f0f63e7e6b64e3a183a7ea4118b2527d734951093503 | MIT |
| PAULA_X_PRODUCTION_PACKAGE_v1.0.0.zip | 488 | 31 819 148 B | c3ca2269222ea40f9f7d5bbf52a496c3476be22c12b9ead63b0a20c4b8f8b6d4 | MIT |
| zenoh-main.zip | 799 | 2 134 530 B | 3d1b9e16d47b248b64e95ae621d5bf257477da89383ebf018b582f050191945b | EPL-2.0 OR Apache-2.0 |

## Duplikaty i niedostępna pozycja
Sześć dokładnych duplikatów z Batch 007: chat-ui-main.zip, docs-main.zip, CfC-main.zip, ncps-master.zip, nvidia-gpu-setup-quickstart-examples-main.zip, serverless-gaming-agent-main.zip. Nie utworzono nowych rekordów dla tych samych SHA-256.
speculative-decoding-example-vllm-blackwell-main.zip nie było dostępne pod przekazaną ścieżką. Nie dopisano go do manifestu i nie zaliczono do CRC.

## PAULA X — ocena i granice dowodowe
PAULA.zip zawiera źródła PAULA X Mind Engine 4.9, dokumentację wersji 4.2–4.9, moduły Python, natywne komponenty C++/Rust, aktywa głosowe, model registry, HyperION, OCX, UIR/Genesis i dokumentację bezpieczeństwa. Licencja kodu wskazana jako MIT. Licencja kodu nie przenosi praw do nagrań głosu, publikacji, dokumentów ani wag modeli. Nie publikować ich automatycznie.

Dokumentacja wyraźnie oznacza fizyczne Android/SDR/FPGA, runtime GNU Radio 4, GPU/FlashAttention, produkcyjne RSI, świadomość fenomenalną i ASI jako niezrealizowane lub nieudowodnione. Weryfikacja 4.9 opisuje testy lokalne i symulacje, nie testy na fizycznym sprzęcie.

PAULA_X_PRODUCTION_PACKAGE_v1.0.0 to samodzielna paczka PAULA X 4.9 z modułem paula_x.assurance: kanoniczny JSON, HMAC-SHA256, tenant scope, TTL, idempotencja, SQLite WAL, HMAC audit chain, recovery, bounded queue, circuit breaker, telemetria i deterministyczny symulator.

Raport paczki deklaruje 461 testów Python PASS, 89/89 przypadków symulacji PASS, CTest 4/4 oraz lokalny build/import wheel. To wyniki deklarowane przez dołączone raporty; nie uruchamiałem ich ponownie w tej analizie. Raport sam stwierdza NOT DEPLOYED; NOT PRODUCTION VERIFIED. Symulacja 3 wirtualnych węzłów zakłada wspólny liniowalny rejestr i nie dowodzi fizycznej replikacji, HA, HSM, FPGA ani pracy na Androidzie. Zewnętrzny audyt został administracyjnie uchylony, a nie przeprowadzony.

Brak pełnego locka i wheelhouse dla wszystkich extras. Opcjonalny eclipse-zenoh nie był zainstalowany w opisanym środowisku testowym; testy GGUF używają mock runtime, a wagi nie są dołączone. XTTS-v2 ma Coqui Public Model License z ograniczeniem niekomercyjnym. Głos i inne aktywa wymagają osobnego zarządzania prawami.

**Rekomendacja:** traktować pakiet produkcyjny jako główne źródło referencyjne PAULA X do dalszego przeglądu, ale nie instalować ani nie integrować automatycznie. Najpierw porównać oba archiwa plik po pliku, sprawdzić manifesty SHA-256, logi testowe, zależności, native bindings i granice zaufania. Nie deklarować gotowości produkcyjnej.

## Zenoh
Zenoh 1.10.2 to Rust workspace dla pub/sub, store/query i compute, z routerem zenohd, pluginami, transportami TCP/TLS/UDP/QUIC/WS/Unix/vsock, shared memory i API zenoh/zenoh-ext. Licencja workspace: EPL-2.0 OR Apache-2.0. README zaznacza, że wewnętrzne crates w commons nie mają stabilnego API; integrować się przez publiczne zenoh i zenoh-ext.

Dwa symlinki:
- ci/nostd-check/rust-toolchain.toml -> ../../rust-toolchain.toml
- zenoh/DEFAULT_CONFIG.json5 -> ../DEFAULT_CONFIG.json5

Nie są same w sobie podejrzane, ale wymagają kontrolowanego, symlink-aware checkout/extraction i sprawdzenia, czy target pozostaje wewnątrz repo. Nie rozpakowywać ZIP naiwnym extractorem.

Rola dla Chat+: kandydat na transport zdarzeń i komunikację między procesami/urządzeniami, nie zamiennik domenowych kontraktów aplikacji. Wymaga adaptera, auth, ACL, TLS, testów partition/reconnect/backpressure, QoS, persistence i offline queue. Nie zakładać, że Zenoh samo rozwiązuje tożsamość użytkownika ani autoryzację.

## Następne bramy
- [ ] Pełny review per-file 1 688 plików z trzech nowych archiwów.
- [ ] Porównanie PAULA.zip z PAULA_X_PRODUCTION_PACKAGE plik po pliku i potwierdzenie manifestów.
- [ ] Niezależne uruchomienie testów PAULA offline, bez pobierania modeli i dostępu do sekretów.
- [ ] Audyt HMAC/journal/recovery: crash consistency, tenant isolation, replay, concurrency, path/symlink escape, backup/restore.
- [ ] Weryfikacja licencji aktywów głosowych, dokumentów, wag i opcjonalnych extras.
- [ ] Zenoh: safe symlink handling, public API adapter, TLS/auth/ACL, reconnect/offline/backpressure tests.
- [ ] Uzupełnić brakujące speculative-decoding ZIP, jeśli ma należeć do tej partii.
- [ ] Integracja źródeł dopiero po sygnale „to już wszystko”.
