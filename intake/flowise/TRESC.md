# flowise — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `Flowise-main.zip` |
| SHA-256 | `23ccb687332cb69bb8b95bf7847f9f933101c82742aa2423e46fa62703062fff` |
| Rozmiar ZIP | 25 212 609 B (24,04 MiB) |
| Wpisy ZIP | 3 150 (2 450 plików, 700 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 43 859 772 B (41,83 MiB) |
| Korzeń w ZIP | `Flowise-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip), brak symlinków i oznak bomby ZIP |
| Pliki wykonywalne / wagi | Brak binariów i wag; 1 317 × `.ts`, 286 × `.jsx`, 155 × `.tsx`, 102 × `.js`; duże GIF-y demonstracyjne w `images/` (20,3 MB) |
| Sekrety (tylko nazwy) | Szablony `.env.example` (docker, worker, agentflow) oraz liczne pliki definicji poświadczeń `packages/components/credentials/*.credential.ts` (schematy pól, nie wartości). Treści sekretów nie pobierano |

## Co to jest

Flowise — wizualny builder przepływów LLM (chatflow/agentflow) w TypeScript: edytor węzłów, setki komponentów integracji (modele, bazy wektorowe, narzędzia, agenci), serwer Node, marketplace gotowych przepływów, wdrożenie Docker. Produkt serwerowo-webowy, nie mobilny.

## Licencja (zweryfikowana w pliku)

`LICENSE.md` — licencja **podzielona**:

- Treść spoza katalogu enterprise: **Apache License 2.0**.
- `packages/server/src/enterprise/` oraz pliki z jawną notą (np. `IdentityManager.ts`): **licencja komercyjna** FlowiseAI — tego kodu nie kopiować ani nie używać bez umowy.
- Komponenty osób trzecich: własne licencje.

## Główne katalogi

- `packages/` — 2 386 plików, 21 323 063 B (ui, server, components, agentflow)
- `images/` — 5 plików, 20 284 617 B (materiały demonstracyjne)
- `docker/` — 12 plików; `i18n/` — 6 plików

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Model danych przepływu (węzły, krawędzie, zmienne, poświadczenia jako osobne obiekty) i katalog typów komponentów to dobra referencja dla własnego edytora agentów/workflow w Chat+ — komplementarna do Dify, lżejsza. Do APK nie trafia kod Node/React; ewentualne fragmenty Apache-2.0 tylko z atrybucją/NOTICE i z wyłączeniem katalogu enterprise.

## Decyzja i priorytet

- **Decyzja: własny zamiennik** (model przepływu i typy węzłów reimplementowane w Kotlinie/Compose; katalog enterprise pod licencją komercyjną wykluczony bezwzględnie)
- **Priorytet: 4/5**
