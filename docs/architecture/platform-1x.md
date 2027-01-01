# Chat+ Platform Core — punkty 1.1–1.10

Platforma ma pięć warstw: `domain`, `application/use-cases`, `data/adapters`,
`platform`, `ui`. Rdzeń `chatcore/platform_core.py` definiuje sześć stabilnych
portów: `InferenceEngine`, `ModelRepository`, `AgentRuntime`, `ToolExecutor`,
`MessagingProvider` i `ObjectStorage`. Porty nie importują SDK dostawców.

`UiState` ogranicza stany do `Idle`, `Loading`, `Success`, `Empty`, `Error`,
`Cancelled`, `Offline` i odrzuca sprzeczne kombinacje. `PlatformFailure`,
`RetryPolicy` i `run_with_retry` realizują retry tylko dla błędów retryable, z
limitem prób i backoffem. `OfflineQueue` zapewnia kolejność, idempotency key,
retry, limit pojemności i jawne rozstrzyganie konfliktu.

`RedactingFormatter`/`redacted_message` usuwają tokeny, hasła, klucze API i
numery telefonów. `Metrics` udostępnia p50/p95/p99, gauge i counter. Pomiary
urządzeniowe CPU/GPU, energii, temperatury i klatek są adapterami platformowymi;
rdzeń nie udaje pomiaru sprzętowego.

`FaultSimulator` obejmuje offline, timeout, 429, 5xx, przerwane pobieranie,
brak miejsca, brak pamięci, konflikt i restart procesu. `TEST_PYRAMID` jawnie
opisuje unit, contract, integration, instrumentation i E2E. `omega_platform_gate.py`
emituje deterministyczny raport JSON. Android instrumentation/E2E pozostają
osobną bramką HIL i nie są fałszywie oznaczane jako wykonane.
