# Przypinanie wersji i NOTICE — 37 pozycji „włączyć z atrybucją”

Stan na 30.12.2026, po zamknięciu integracji 235/235 falami 1–4.
Kryterium: kategoria wdrożenia „włączyć z atrybucją po przypięciu wersji”
z dokumentów fal 1–4. Wersja/commit wyłącznie z rejestru
`docs/COMPONENTS.md`; pozycje bez commita w rejestrze są oznaczone
do intake z repo źródłowego — wersji nie wymyślamy. W tym kroku
nic nie kopiowano; to rejestr przypięć i tekstów atrybucji.

**Podsumowanie: 37/37 przypiętych — 27 commitem z rejestru, 10 intake HEAD+LICENSE 30.12.2026. Do intake: 0.**

Zasady włączenia każdej pozycji:

1. Pobierać dokładnie przypięty commit, nie ruchomy HEAD.
2. Przed kopiowaniem zweryfikować plik LICENSE w tym commicie
   (submoduły/vendor osobno — patrz uwagi w rejestrze).
3. Dołączyć tekst licencji i wpis atrybucji do `NOTICE`
   (generowany z rejestru assetów: `chatcore/pinning.py`).
4. Pozycja bez przypięcia nie wchodzi do paczki (bramka fail-closed).

## Fala 1 (6)

| # | Repozytorium | Moduł | Licencja | Wersja/commit | Status | Atrybucja (NOTICE) |
|---|---|---|---|---|---|---|
| 52 | localmind | MCP | MIT (Abdul Momin Sakib) | `6d90b72` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | localmind — licencja MIT, autorzy: Abdul Momin Sakib; zachować tekst licencji i atrybucję przy dystrybucji |
| 53 | llama.cpp | modele/RAG | MIT (ggml authors); `licenses/` osobno | `f7b4d5d` (master) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | llama.cpp — licencja MIT, autorzy: ggml authors; zachować tekst licencji i atrybucję przy dystrybucji |
| 55 | llmedge | głos | Apache-2.0; submoduły llama/whisper/stable-diffusion.cpp osobno | `d59a644` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | llmedge — licencja Apache-2.0; zachować tekst licencji i atrybucję przy dystrybucji |
| 61 | hermes-mobile | agenci/pamięć | Apache-2.0 | `e948777` (dev) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | hermes-mobile — licencja Apache-2.0; zachować tekst licencji i atrybucję przy dystrybucji |
| 79 | Llamatik | głos | MIT | `1872245` intake 30.12.2026 | przypięta (intake; LICENSE: MIT) | Llamatik — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |
| 80 | local-llms-on-android | rdzeń czatu/LLM | MIT | `6f6ccfb` intake 30.12.2026 | przypięta (intake; LICENSE: MIT) | local-llms-on-android — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |

## Fala 2 (13)

| # | Repozytorium | Moduł | Licencja | Wersja/commit | Status | Atrybucja (NOTICE) |
|---|---|---|---|---|---|---|
| 37 | mobile-use | agenci/pamięć | Apache-2.0 + NOTICE | `84d53ce` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mobile-use — licencja Apache-2.0; zachować tekst licencji i atrybucję przy dystrybucji |
| 38 | mobile-mcp | MCP | Apache-2.0 | `f097d50` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mobile-mcp — licencja Apache-2.0; zachować tekst licencji i atrybucję przy dystrybucji |
| 41 | MetaGPT | agenci/pamięć | MIT | `cc5b39e` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | MetaGPT — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |
| 46 | mcpo | MCP | MIT (Open WebUI) | `d8778f6` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mcpo — licencja MIT, autorzy: Open WebUI; zachować tekst licencji i atrybucję przy dystrybucji |
| 48 | MCP-Server-Eleven-Labs | MCP | MIT (fotografandrzejmikulski-bit) | `8931ed9` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | MCP-Server-Eleven-Labs — licencja MIT, autorzy: fotografandrzejmikulski-bit; zachować tekst licencji i atrybucję przy dystrybucji |
| 50 | material-design-icons | ikony/dokumentacja | Apache-2.0 (Google) | `3ccf481` (master) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | material-design-icons — licencja Apache-2.0, autorzy: Google; zachować tekst licencji i atrybucję przy dystrybucji |
| 57 | langgraph | agenci/pamięć | MIT (LangChain, Inc.) | `4c416a0` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | langgraph — licencja MIT, autorzy: LangChain, Inc.; zachować tekst licencji i atrybucję przy dystrybucji |
| 115 | elevenlabs-android | głos | MIT | `a01b967` intake 30.12.2026 | przypięta (intake; LICENSE: MIT) | elevenlabs-android — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |
| 127 | Librechat-Mobile | rdzeń czatu/LLM | MIT | `98c7703` intake 30.12.2026 | przypięta (intake; LICENSE: MIT) | Librechat-Mobile — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |
| 131 | lucidrag | modele/RAG | Unlicense | `cf0c6e7` intake 30.12.2026 | przypięta (intake; LICENSE: Unlicense) | lucidrag — licencja Unlicense; zachować tekst licencji i atrybucję przy dystrybucji |
| 134 | Omega-Studio | agenci/pamięć | Apache-2.0 | `7782aae` intake 30.12.2026 | przypięta (intake; LICENSE: Apache-2.0) | Omega-Studio — licencja Apache-2.0; zachować tekst licencji i atrybucję przy dystrybucji |
| 137 | open-router-android-client | rdzeń czatu/LLM | MIT | `c1b6018` intake 30.12.2026 | przypięta (intake; LICENSE: MIT) | open-router-android-client — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |
| 145 | stable-diffusion.cpp | foto | MIT | `88411ef` intake 30.12.2026 | przypięta (intake; LICENSE: MIT) | stable-diffusion.cpp — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |

## Fala 3 (6)

| # | Repozytorium | Moduł | Licencja | Wersja/commit | Status | Atrybucja (NOTICE) |
|---|---|---|---|---|---|---|
| 30 | n8n-nodes-futureagi | ikony/dokumentacja | MIT | `b8bb094` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | n8n-nodes-futureagi — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |
| 39 | MMVC_Trainer | głos | MIT | `2f6db66` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | MMVC_Trainer — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |
| 58 | langchain | modele/RAG | MIT (LangChain, Inc.) | `33e3336` (master) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | langchain — licencja MIT, autorzy: LangChain, Inc.; zachować tekst licencji i atrybucję przy dystrybucji |
| 69 | mathematics_dataset | ikony/dokumentacja | Apache-2.0 (DeepMind) | `76942cd` (master) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mathematics_dataset — licencja Apache-2.0, autorzy: DeepMind; zachować tekst licencji i atrybucję przy dystrybucji |
| 158 | Agents-for-Humans-Hackathon | agenci/pamięć | MIT | `a1d7d73` intake 30.12.2026 | przypięta (intake; LICENSE: MIT) | Agents-for-Humans-Hackathon — licencja MIT; zachować tekst licencji i atrybucję przy dystrybucji |
| 177 | compose-multiplatform | App Builder | Apache-2.0 | `7b5bcca` intake 30.12.2026 | przypięta (intake; LICENSE.txt: Apache-2.0) | compose-multiplatform — licencja Apache-2.0; zachować tekst licencji i atrybucję przy dystrybucji |

## Fala 4 (12)

| # | Repozytorium | Moduł | Licencja | Wersja/commit | Status | Atrybucja (NOTICE) |
|---|---|---|---|---|---|---|
| 19 | Omega-X-Evolution- | modele/RAG | Apache-2.0 (baza ShinkaEvolve) | `cdb67fe` 11.12.2026 | przypięta (commit z rejestru COMPONENTS.md) | Omega-X-Evolution- — licencja Apache-2.0, autorzy: baza ShinkaEvolve; zachować tekst licencji i atrybucję przy dystrybucji |
| 20 | OMEGA-Professional-Studio-PS | foto | dual MIT + Apache-2.0 (PhotoCraft) | `f784232` 03.12.2026 | przypięta (commit z rejestru COMPONENTS.md) | OMEGA-Professional-Studio-PS — licencja MIT OR Apache-2.0, autorzy: PhotoCraft; zachować tekst licencji i atrybucję przy dystrybucji |
| 33 | multidim-image-augmentation | foto | Apache-2.0 (google-deepmind) | `ae6328c` (master) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | multidim-image-augmentation — licencja Apache-2.0, autorzy: google-deepmind; zachować tekst licencji i atrybucję przy dystrybucji |
| 35 | mujoco | Game Builder | Apache-2.0 | `0eaa683` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mujoco — licencja Apache-2.0; zachować tekst licencji i atrybucję przy dystrybucji |
| 42 | Meta3D | Game Builder | MIT (Meta3D authors) | `d5494fd` (master) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | Meta3D — licencja MIT, autorzy: Meta3D authors; zachować tekst licencji i atrybucję przy dystrybucji |
| 47 | mcp-server-phone | MCP | MIT (VirtualSMS) | `66a2c98` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mcp-server-phone — licencja MIT, autorzy: VirtualSMS; zachować tekst licencji i atrybucję przy dystrybucji |
| 49 | mcp-server | MCP | MIT (SMS SERVICES PTE. LTD.) | `a49b7c3` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mcp-server — licencja MIT, autorzy: SMS SERVICES PTE. LTD.; zachować tekst licencji i atrybucję przy dystrybucji |
| 56 | lean4 | ikony/dokumentacja | Apache-2.0 (+ `LICENSES/`) | `0ec1c28` (master) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | lean4 — licencja Apache-2.0, autorzy: + `LICENSES/`; zachować tekst licencji i atrybucję przy dystrybucji |
| 65 | maui | App Builder | MIT (.NET Foundation) + THIRD-PARTY-NOTICES | `66a7111` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | maui — licencja MIT, autorzy: .NET Foundation; zachować tekst licencji i atrybucję przy dystrybucji |
| 67 | mathlib4 | ikony/dokumentacja | Apache-2.0 | `1eca142` (master) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mathlib4 — licencja Apache-2.0; zachować tekst licencji i atrybucję przy dystrybucji |
| 68 | mathematics_in_lean | ikony/dokumentacja | Apache-2.0 | `c6bf9de` (master) 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mathematics_in_lean — licencja Apache-2.0; zachować tekst licencji i atrybucję przy dystrybucji |
| 70 | mathematics_conjectures | ikony/dokumentacja | Apache-2.0 (kod); dane/wagi CC BY 4.0 wg README | `a38b950` 29.11.2026 | przypięta (commit z rejestru COMPONENTS.md) | mathematics_conjectures — licencja Apache-2.0, autorzy: kod; zachować tekst licencji i atrybucję przy dystrybucji |

## Uwagi

- `autogen` (CC-BY-4.0) nie jest w tej liście: ma osobną kategorię
  „referencja projektowa; treści tylko z atrybucją CC-BY”.
- Pozycje dual-licencyjne i z danymi CC BY (np. mathematics_conjectures)
  wymagają przy intake rozdzielenia kodu i danych w NOTICE.
- NOTICE zawiera wszystkie 37 pozycji przypiętych.

## Intake 30.12.2026 i gotowość rdzenia

10 pozycji bez commita: HEAD domyślnej gałęzi i plik LICENSE odczytane
z repo źródłowych mojealterego (tylko odczyt, oryginały bez zmian).
Wszystkie permissive: 7× MIT, 2× Apache-2.0, 1× Unlicense — żadna
nie wymagała przeniesienia do własnego zamiennika ani zapory.
Szczegóły: `docs/INTAKE-10-I-RDZEN.md`.

Weryfikacja LICENSE w przypiętych commitach rdzenia:

- llama.cpp `f7b4d5d` — LICENSE: MIT, Copyright (c) 2023-2026 The ggml authors. Gotowy do włączenia z atrybucją; `licenses/` i vendor osobno.
- llmedge `d59a644` — LICENSE: Apache-2.0. Gotowy z atrybucją; submoduły llama/whisper/stable-diffusion.cpp osobno.
- localmind `6d90b72` — LICENSE: MIT, Copyright (c) 2026 Abdul Momin Sakib. Gotowy z atrybucją.
