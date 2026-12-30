# Fala 4 integracji — status wdrożenia 31 pozycji (prio ≤2)

Ostatnia fala rejestru: każda pozycja ma intake licencji z rejestru
(`docs/COMPONENTS.md`), decyzję wdrożeniową (włącz / własny zamiennik /
zapora IPC-MCP / referencja / odrzuć), moduł docelowy, kontrakt interfejsu
i następny krok. Dane maszynowe: `docs/fala-4-integracja.json`.
**Pokrycie 31/31, łącznie fale 1–4: 235/235 — zweryfikowane skryptem**
(`chatcore/tests/test_fala4.py` porównuje z `docs/integracja-wszystkich.json`
i plikami fal 1–3). Pozycje odrzucone są zamknięte decyzją licencyjną/
zakresową, nie pominięte.

Decyzje: włączyć z atrybucją po przypięciu wersji: 12; własny zamiennik zgodny z projektem: 9; odrzucić / nie kopiować (licencja lub brak związku): 7; referencja projektowa (wzorzec, bez kopiowania kodu): 2; zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować): 1.
Moduły: ikony/dokumentacja: 12; Game Builder: 5; foto: 4; modele/RAG: 3; MCP: 3; wideo: 2; głos: 1; App Builder: 1.

| # | Repozytorium | Prio | Moduł | Licencja (intake) | Decyzja | Kontrakt | Następny krok |
|---|---|---|---|---|---|---|---|
| 12 | ai-game-builder | 2 | Game Builder | brak; submoduły = cudze licencje | własny zamiennik zgodny z projektem | JSON IR (gamebuilder/) | napisać własną implementację kontraktu |
| 13 | Super-Brain- | 2 | modele/RAG | brak; pochodzenie `packages/*.b64` i referencji nieustalone | własny zamiennik zgodny z projektem | RagIndex (chatcore/rag.py) | napisać własną implementację kontraktu |
| 14 | Digital-Life | 2 | ikony/dokumentacja | brak w root; licencje podkomponentów | własny zamiennik zgodny z projektem | AssetRegistry (chatcore/assets.py) | napisać własną implementację kontraktu |
| 15 | Sms-gateway | 2 | głos | brak; usługi zewnętrzne własne licencje | własny zamiennik zgodny z projektem | VoiceEngine (chatcore/voice.py) | napisać własną implementację kontraktu |
| 16 | Problemy-milenijne | 1 | ikony/dokumentacja | brak; `materiały źródłowe/` niezweryfikowane | własny zamiennik zgodny z projektem | AssetRegistry (chatcore/assets.py) | napisać własną implementację kontraktu |
| 17 | AI-New | 1 | ikony/dokumentacja | brak; Mathlib Apache-2.0 upstream | referencja projektowa (wzorzec, bez kopiowania kodu) | AssetRegistry (chatcore/assets.py) | wdrożyć wzorzec we własnym kodzie |
| 18 | New-Math-Engine | 1 | MCP | brak | referencja projektowa (wzorzec, bez kopiowania kodu) | McpClient (chatcore/mcp.py) | wdrożyć wzorzec we własnym kodzie |
| 19 | Omega-X-Evolution- | 2 | modele/RAG | Apache-2.0 (baza ShinkaEvolve) | włączyć z atrybucją po przypięciu wersji | RagIndex (chatcore/rag.py) | przypiąć wersję + NOTICE przy włączeniu |
| 20 | OMEGA-Professional-Studio-PS | 1 | foto | dual MIT + Apache-2.0 (PhotoCraft) | włączyć z atrybucją po przypięciu wersji | PhotoEditQueue / EXIF (chatcore/photo.py) | przypiąć wersję + NOTICE przy włączeniu |
| 28 | GeoDepth | 2 | foto | brak; DA3 Apache-2.0 wg NOTICE | własny zamiennik zgodny z projektem | PhotoEditQueue / EXIF (chatcore/photo.py) | napisać własną implementację kontraktu |
| 29 | n8n-nodes-useapi | 2 | wideo | brak pliku; `package.json` MIT (upstream) | własny zamiennik zgodny z projektem | VideoTimeline / EDL (chatcore/video.py) | napisać własną implementację kontraktu |
| 32 | MumbleLink | 1 | Game Builder | **LGPL-3.0** | odrzucić / nie kopiować (licencja lub brak związku) | JSON IR (gamebuilder/) | brak — pozycja zamknięta decyzją; wraca tylko po zmianie licencji/zakresu |
| 33 | multidim-image-augmentation | 1 | foto | Apache-2.0 (google-deepmind) | włączyć z atrybucją po przypięciu wersji | PhotoEditQueue / EXIF (chatcore/photo.py) | przypiąć wersję + NOTICE przy włączeniu |
| 34 | mujoco_menagerie | 1 | Game Builder | agregat licencji per katalog (MIT/BSD/Apache i in.) | odrzucić / nie kopiować (licencja lub brak związku) | JSON IR (gamebuilder/) | brak — pozycja zamknięta decyzją; wraca tylko po zmianie licencji/zakresu |
| 35 | mujoco | 1 | Game Builder | Apache-2.0 | włączyć z atrybucją po przypięciu wersji | JSON IR (gamebuilder/) | przypiąć wersję + NOTICE przy włączeniu |
| 36 | motion-forecasting | 1 | ikony/dokumentacja | **CC BY-NC 4.0** | odrzucić / nie kopiować (licencja lub brak związku) | AssetRegistry (chatcore/assets.py) | brak — pozycja zamknięta decyzją; wraca tylko po zmianie licencji/zakresu |
| 40 | mini-mobile-7 | 1 | ikony/dokumentacja | brak | własny zamiennik zgodny z projektem | AssetRegistry (chatcore/assets.py) | napisać własną implementację kontraktu |
| 42 | Meta3D | 2 | Game Builder | MIT (Meta3D authors) | włączyć z atrybucją po przypięciu wersji | JSON IR (gamebuilder/) | przypiąć wersję + NOTICE przy włączeniu |
| 43 | mersenne-twister-predictor | 1 | ikony/dokumentacja | **brak pliku LICENSE** | odrzucić / nie kopiować (licencja lub brak związku) | AssetRegistry (chatcore/assets.py) | brak — pozycja zamknięta decyzją; wraca tylko po zmianie licencji/zakresu |
| 44 | mdas_mongodb | 1 | foto | **brak pliku LICENSE** | odrzucić / nie kopiować (licencja lub brak związku) | PhotoEditQueue / EXIF (chatcore/photo.py) | brak — pozycja zamknięta decyzją; wraca tylko po zmianie licencji/zakresu |
| 47 | mcp-server-phone | 2 | MCP | MIT (VirtualSMS) | włączyć z atrybucją po przypięciu wersji | McpClient (chatcore/mcp.py) | przypiąć wersję + NOTICE przy włączeniu |
| 49 | mcp-server | 2 | MCP | MIT (SMS SERVICES PTE. LTD.) | włączyć z atrybucją po przypięciu wersji | McpClient (chatcore/mcp.py) | przypiąć wersję + NOTICE przy włączeniu |
| 51 | MaxVideoAi | 1 | wideo | **BSL 1.1** (Adrien Millot) + NOTICE | odrzucić / nie kopiować (licencja lub brak związku) | VideoTimeline / EDL (chatcore/video.py) | brak — pozycja zamknięta decyzją; wraca tylko po zmianie licencji/zakresu |
| 56 | lean4 | 2 | ikony/dokumentacja | Apache-2.0 (+ `LICENSES/`) | włączyć z atrybucją po przypięciu wersji | AssetRegistry (chatcore/assets.py) | przypiąć wersję + NOTICE przy włączeniu |
| 60 | hhvm | 1 | ikony/dokumentacja | PHP License 3.01 + Zend Engine License 2.0 (brak zwykłego LICENSE) | odrzucić / nie kopiować (licencja lub brak związku) | AssetRegistry (chatcore/assets.py) | brak — pozycja zamknięta decyzją; wraca tylko po zmianie licencji/zakresu |
| 64 | MaxKB | 2 | modele/RAG | **GPL-3.0** | zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować) | RagIndex (chatcore/rag.py) | napisać własną implementację kontraktu / adapter IPC-MCP |
| 65 | maui | 1 | App Builder | MIT (.NET Foundation) + THIRD-PARTY-NOTICES | włączyć z atrybucją po przypięciu wersji | App IR (appbuilder/) | przypiąć wersję + NOTICE przy włączeniu |
| 66 | MATS-Grants | 2 | ikony/dokumentacja | **brak pliku LICENSE** (kod własny) | własny zamiennik zgodny z projektem | AssetRegistry (chatcore/assets.py) | napisać własną implementację kontraktu |
| 67 | mathlib4 | 2 | ikony/dokumentacja | Apache-2.0 | włączyć z atrybucją po przypięciu wersji | AssetRegistry (chatcore/assets.py) | przypiąć wersję + NOTICE przy włączeniu |
| 68 | mathematics_in_lean | 1 | ikony/dokumentacja | Apache-2.0 | włączyć z atrybucją po przypięciu wersji | AssetRegistry (chatcore/assets.py) | przypiąć wersję + NOTICE przy włączeniu |
| 70 | mathematics_conjectures | 1 | ikony/dokumentacja | Apache-2.0 (kod); dane/wagi CC BY 4.0 wg README | włączyć z atrybucją po przypięciu wersji | AssetRegistry (chatcore/assets.py) | przypiąć wersję + NOTICE przy włączeniu |
