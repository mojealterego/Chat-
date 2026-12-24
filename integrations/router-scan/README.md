# Router Scan module — quarantined

The supplied rs-module archive contains eight files:

| File | Decision |
|---|---|
| install.sh | Replaced by a fail-closed installer; original used chmod 777 and privileged writes |
| delete.sh | Replaced by a fail-closed remover; original deleted global paths without ownership checks |
| info.md | Preserved as provenance evidence; explicitly declares proprietary software and possible telemetry |
| extra/rs | Not integrated: proprietary executable, no source or verifiable build provenance |
| extra/liblibrouter.so | Not integrated: proprietary native library; no source, SBOM, or trust evidence |
| extra/auth_basic.txt | Rejected: credential/default-authentication material |
| extra/auth_digest.txt | Rejected: credential/default-authentication material |
| extra/auth_form.txt | Rejected: credential/default-authentication material |

Chat+ does not distribute or execute this module. The replacement scripts fail closed and do not touch the device. Reconsideration requires written redistribution rights, source code, reproducible build instructions, dependency/SBOM data, telemetry disclosure, and an independent binary review.
