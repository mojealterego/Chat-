# Awesome Private AI — inwentaryzacja paczki do Chat+

Data inwentaryzacji: 2026-12-30. Metoda: tylko odczyt listy ZIP oraz tekstów
README/licencji (w sandboxie `/opt/hatch/bin/run-sandboxed`). Nic nie
rozpakowano i nie wykonano żadnego kodu z paczki.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `awesome-private-ai-main.zip` |
| SHA-256 | `6a9483c4b97a63f2e4d14bce63cd9484f3d49f4a1da1ad310c38e350b2e7670f` |
| Rozmiar ZIP | 15 670 B |
| Wpisy w ZIP | 8 (5 plików, 3 katalogi) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 36 468 B, współczynnik ≈ 2,33 |
| Katalog główny w paczce | `awesome-private-ai-main/` |
| Bezpieczeństwo ZIP | brak ścieżek bezwzględnych/`..`/backslash (zip-slip), brak symlinków, brak wpisów szyfrowanych, brak oznak bomby ZIP |
| Licencja | **CC0 1.0 Universal** — zweryfikowana z pliku `LICENSE` i sekcji License w README |
| Decyzja dla Chat+ | **włączyć** (jako dokumentację/referencję, nie kod) |
| Priorytet | **3/5** (5 = najwyższy) |

## Co to jest

Kuratowana lista „awesome” narzędzi, frameworków i zasobów do prywatnego
uruchamiania AI (on-prem, air-gapped, self-hosted). Czysta dokumentacja —
żadnego kodu aplikacji. Kategorie README: Inference Runtimes & Backends
(m.in. llama.cpp, Ollama, vLLM, MLC LLM, Jan, LM Studio), Model Management
& Serving, Fine-Tuning & Adapters, Quantization & Compression, Vector
Databases & Embeddings, Agents & Orchestration, Privacy/Security/Governance,
Observability & Evaluation, Models for Private Deployment, UI & Interaction
Layers, Image & Video Generation, Speech & Audio, Datasets, Learning
Resources, AI Routers & API Aggregators.

## Spis treści paczki (kompletny — paczka jest mała)

- `README.md` — 23 668 B, właściwa lista.
- `LICENSE` — 7 048 B, tekst CC0 1.0.
- `CLAUDE.md` — 2 304 B; `CONTRIBUTING.md` — 1 501 B.
- `.github/workflows/claude.yml` — 1 947 B (workflow CI repozytorium listy;
  nie wykonywano).

## Licencje i zależności (zweryfikowane z paczki)

- Lista: CC0 1.0 — można kopiować i adaptować bez warunków. Uwaga: CC0
  obejmuje samą listę, nie linkowane projekty; każdy linkowany projekt ma
  własną licencję, do sprawdzenia osobno przed użyciem.

## Sekrety i treści NSFW

- Pliki sekretopodobne: brak.
- Treści NSFW: nie stwierdzono.

## Wkład do Chat+

Wkład referencyjny: mapa ekosystemu prywatnej/lokalnej AI przydatna przy
wyborach architektonicznych Chat+ (runtime'y GGUF i mobilne, np. llama.cpp
i MLC LLM; kwantyzacja; bazy wektorowe pod RAG; narzędzia prywatności).
Nie wnosi kodu ani komponentów do wbudowania; wartość to skrócenie researchu
i lista kandydatów do dalszej inwentaryzacji.

## Decyzja

**Włączyć jako dokumentację/referencję, priorytet 3/5.** CC0 pozwala trzymać
kopię/adaptację w repo; linkowane projekty oceniać osobno (licencja,
dojrzałość, wsparcie Androida) przed jakimkolwiek włączeniem kodu.
