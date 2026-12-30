# Intake 10 pozycji i gotowość rdzenia — 30.12.2026

Źródła: repozytoria mojealterego, tylko odczyt HEAD domyślnej gałęzi i LICENSE. Oryginały bez zmian, sekrety pominięte, nic nie kopiowano.

| Repozytorium | Commit HEAD | LICENSE w pliku | Decyzja |
|---|---|---|---|
| Llamatik | `1872245` | LICENSE: MIT (Ferran Pons) | przypięta, włączyć z atrybucją |
| local-llms-on-android | `6f6ccfb` | LICENSE: MIT (dinesh_s) | przypięta, włączyć z atrybucją |
| elevenlabs-android | `a01b967` | LICENSE: MIT (ElevenLabs) | przypięta, włączyć z atrybucją |
| Librechat-Mobile | `98c7703` | LICENSE: MIT | przypięta, włączyć z atrybucją |
| lucidrag | `cf0c6e7` | LICENSE: Unlicense | przypięta, włączyć z atrybucją |
| Omega-Studio | `7782aae` | LICENSE: Apache-2.0 | przypięta, włączyć z atrybucją |
| open-router-android-client | `c1b6018` | LICENSE: MIT (Nu11Object) | przypięta, włączyć z atrybucją |
| stable-diffusion.cpp | `88411ef` | LICENSE: MIT (leejet) | przypięta, włączyć z atrybucją |
| Agents-for-Humans-Hackathon | `a1d7d73` | LICENSE: MIT (Andrzej Mikulski) | przypięta, włączyć z atrybucją |
| compose-multiplatform | `7b5bcca` | LICENSE.txt: Apache-2.0 (JetBrains) | przypięta, włączyć z atrybucją |

Wynik: 10/10 permissive (7 MIT, 2 Apache-2.0, 1 Unlicense); 0 przeniesień do własnego zamiennika/zapory. Rejestr: 37/37 przypiętych, NOTICE kompletny.

## Rdzeń — weryfikacja LICENSE w przypiętych commitach

- llama.cpp `f7b4d5d`: MIT (The ggml authors) — gotowy; przy włączeniu dołączyć LICENSE+NOTICE, `licenses/`/vendor sprawdzić osobno.
- llmedge `d59a644`: Apache-2.0 — gotowy; submoduły osobno.
- localmind `6d90b72`: MIT (Abdul Momin Sakib) — gotowy.

Następny krok włączenia: pobrać dokładnie przypięte commity (JNI/NDK dla llama.cpp), bez ruchomych HEAD-ów.
