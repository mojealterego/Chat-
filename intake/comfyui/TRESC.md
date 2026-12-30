# comfyui — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu, nie rozpakowywano paczki do uruchomienia. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `ComfyUI-master.zip` |
| SHA-256 | `d48a181bac9ec6af0ae18cd081af2b06dc03b00c4c15793a76123ae82c20dc70` |
| Rozmiar ZIP | 13 626 371 B (13,00 MiB) |
| Wpisy ZIP | 1 566 (1 351 plików, 215 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 49 948 487 B (47,63 MiB) |
| Współczynnik kompresji | 3,75 |
| Korzeń w ZIP | `ComfyUI-master/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych i `..` (zip-slip); brak symlinków i oznak bomby ZIP |
| Pliki wykonywalne / skrypty | Brak binariów i wag modeli w paczce; 1 048 × `.py`, 10 × `.bat` |
| Sekrety (tylko nazwy) | Brak plików `.env`, kluczy i poświadczeń |

## Co to jest

ComfyUI w wersji deklarowanej w `pyproject.toml` jako **0.45.0** (Python ≥ 3.10) — modularny silnik generowania treści AI (głównie obrazu/wideo) oparty o graf węzłów: workflow JSON, kolejka zadań, węzły modeli dyfuzyjnych, API i frontend webowy. Zależności m.in. `torch`, `transformers`, `safetensors`, `aiohttp`, pakiety frontendowe Comfy.

## Licencja (zweryfikowana w pliku)

`LICENSE` — **GNU General Public License Version 3** (GPL-3.0, copyleft); `pyproject.toml`: `license = { file = "LICENSE" }`. Niezgodna z włączeniem kodu do Chat+ bez objęcia projektu GPL — kodu nie kopiować.

## Główne katalogi

- `comfy/` — 385 plików, 34 672 501 B (silnik i modele)
- `blueprints/` — 133 pliki, 5 587 285 B (gotowe workflow)
- `comfy_extras/` — 174 pliki, 2 884 516 B; `comfy_api_nodes/` — 110 plików, 2 732 633 B
- `tests-unit/` — 264 pliki, 1 918 947 B; `app/` — 55 plików; `comfy_api/` — 39 plików

Rozszerzenia: `.py` ×1 048, `.json` ×161, `.yml` ×32, `.yaml` ×16, `.md` ×13.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Generowanie obrazu na GPU/desktopie nie pasuje do czatu GGUF na telefonie, a GPL-3.0 wyklucza włączenie kodu. Jedyna użyteczna idea to sam model grafu workflow (węzły, kolejka, parametry jako JSON) jako inspiracja dla przyszłego edytora przepływów agentów — do samodzielnej implementacji, bez kodu i zasobów ComfyUI. Jeśli kiedyś powstanie backend obrazowy, ComfyUI mógłby działać jako osobny, niepołączony proces serwerowy — decyzja odrębna i wymagająca analizy licencyjnej.

## Decyzja i priorytet

- **Decyzja: odrzucić** (GPL-3.0 i brak związku z czatem GGUF; co najwyżej idea grafu workflow do własnej implementacji)
- **Priorytet: 1/5**
