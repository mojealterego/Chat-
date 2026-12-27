# Batch 004 — mobile control, agents, network lab and security tooling

Dziesięć unikalnych archiwów, CRC 10/10 PASS. Pełne dane ZIP i SHA-256 znajdują się w `../archive-manifest.json`; szczegółowy raport plików znajduje się w artefakcie sesji `batch-004-file-inventory.json` (1 272 pliki, SHA-256 per członek archiwum; nie został jeszcze zapisany jako plik repozytorium).

| Archive | Regular files | Expanded bytes | SHA-256 | Decision |
|---|---:|---:|---|---|
| mini-mobile-7-main.zip | 35 | 59,283 | `63e11a037dc10cf016fa1f22e3fad1e6a3bd2c452bb5dc0ba7d2cba7efe28c71` | PENDING |
| mobile-mcp-main.zip | 82 | 1,822,711 | `793bff5decb02a234e3ddcf63a73cbf6835e282b905416859083d7eaa9e10600` | PENDING |
| awesome-gamedev-agent-plugin-v1.1.0.zip | 344 | 2,444,157 | `edfabe2a02171df9baa402d4f15850c49dce74520b32c57ce0b89b857bf6a3d5` | PENDING |
| awesome-gamedev-agent-plugin-v1.0.2.zip | 313 | 2,258,619 | `203be12addfb32b3de5e7d533f0cde5f9e62f46408f0a85216f58283c4cb300a` | REVIEWED_NO_CHANGE — historical version |
| Awesome-AI-Hacking-Agents-main.zip | 1 | 41,697 | `fb26c59f1d2dcd846063b7b9872465519d6c737b4dc90a3b4b08c8c9e1a57930` | REVIEWED_NO_CHANGE |
| OpenHack-main.zip | 300 | 13,329,972 | `3135f345a19e51b9aadce4d5d766e9bd863dc495321b75a261514643cf4d0831` | PENDING — AGPL-3.0 |
| chatbot-main.zip | 183 | 1,183,787 | `7d148dc63d31a2c119d9b59246f86c7658242ea241b611c23ce5b100862a91a9` | PENDING |
| TermuxToNethunter-main.zip | 3 | 20,738 | `c52b4ba558b3d5bb4882120cf62b88bcd6c6c3d9c87631ef0d4c90224bbff8ca` | QUARANTINED |
| rs-module-main.zip | 8 | 12,579,545 | `8757825e4e9fb2e3b53b057267b6b11b562afa8d890943f4f810d72c811cc382` | QUARANTINED |
| searchsploit-module-main.zip | 3 | 296 | `de72e09225e7d679b9d8e36dfd0ed2ca938c0f2ad105f4ca2fa1dc72b03137a7` | QUARANTINED |

## Zasady przyjęcia

- Zero ścieżek traversal/absolutnych, symlinków, encrypted/special entries i kolizji nazw.
- Nie uruchomiono żadnego kodu ani instalatora i nie wykonano ekstrakcji.
- 35 plików zostało przejrzanych selektywnie, 6 plików licencyjnych/NOTICE zachowano, 10 plików/artefaktów zablokowano, 1 221 pozostaje PENDING.
- Hash pliku to dowód tożsamości, nie dowód bezpieczeństwa.

## Wnioski

- Mobile MCP: kandydat na kontrolowany adapter urządzeń przez MCP, ale manifest paczki deklaruje `darwin`; wymaga oddzielnego testu hosta i ograniczeń uprawnień.
- MINI-MOBILE-7: osobne laboratorium prywatnej sieci LTE/5G; fizyczny RF tylko po przejściu bramki prawnej i sprzętowej.
- Awesome GameDev Agent: v1.1.0 (133 skills) zastępuje v1.0.2 (120 skills) jako główny materiał referencyjny; nie instalować duplikatu całego pakietu w aplikacji.
- OpenHack: wyłącznie potencjalny izolowany runner testów dla celów własnych/autoryzowanych; AGPL-3.0.
- Chatbot: wzorce UI/providerów z aplikacji webowej; nie zastępuje natywnego Jetpack Compose.
- TermuxToNethunter, rs-module i SearchSploit installer: kwarantanna ze względu na root, niebezpieczne operacje, niezaufane binaria/credential lists lub nieprzypięte pobieranie.

Pełna analiza: `docs/integrations/batch-004-ecosystem-assessment.md`. Żaden ZIP payload nie został jeszcze zapisany w repo jako plik binarny; indeksowanie nie jest równoznaczne z uploadem archiwów.
