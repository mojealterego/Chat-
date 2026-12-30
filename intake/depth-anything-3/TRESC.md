# Depth Anything 3 — inwentaryzacja paczki do Chat+

Data inwentaryzacji: 2026-12-30. Metoda: tylko odczyt listy ZIP oraz tekstów
README/licencji/manifestów (w sandboxie `/opt/hatch/bin/run-sandboxed`).
Nic nie rozpakowano i nie wykonano żadnego kodu z paczki.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `Depth-Anything-3-main.zip` |
| SHA-256 | `6d2ba1d07a69f3d260394e49c7545aed8f3cc7df8633469ae79782ee34978d42` |
| Rozmiar ZIP | 23 758 048 B (22,66 MiB) |
| Wpisy w ZIP | 163 (133 pliki, 30 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 25 008 449 B (23,85 MiB), współczynnik ≈ 1,05 |
| Katalog główny w paczce | `Depth-Anything-3-main/` |
| Bezpieczeństwo ZIP | brak ścieżek bezwzględnych/`..`/backslash (zip-slip), brak symlinków, brak wpisów szyfrowanych, brak oznak bomby ZIP |
| Licencja | **Apache-2.0** (kod) — zweryfikowana z pliku `LICENSE` i `pyproject.toml`; licencje wag modeli osobno, per model |
| Decyzja dla Chat+ | **odrzucić** (dla rdzenia Chat+) |
| Priorytet | **1/5** (5 = najwyższy) |

## Co to jest

Depth Anything 3 (DA3) — badawczy model wizji komputerowej przewidujący
spójną geometrycznie głębię, pozy kamer i rekonstrukcję 3D z dowolnych
obrazów/wideo (monocular i multi-view depth, pose estimation, 3D Gaussian
estimation). Kod w Pythonie na PyTorchu (98 plików `.py`), z CLI, interfejsem
Gradio, pipeline'em benchmarkowym i wariantem DA3-Streaming do długich
sekwencji wideo. Zależności m.in. torch>=2, torchvision, xformers, open3d,
opencv-python, huggingface_hub — środowisko desktop/serwer z GPU, nie Android.
**W paczce nie ma wag modeli** (brak `.safetensors`/`.pt`/`.onnx`/`.gguf`);
wagi pobiera się osobno, a ich licencje określa tabela Model Zoo w README
(m.in. DA3-BASE, DA3-SMALL, DA3METRIC-LARGE i DA3MONO-LARGE oznaczone jako
Apache 2.0; licencję każdego innego wariantu trzeba zweryfikować przed
użyciem).

## Spis treści paczki (główne elementy)

- `src/depth_anything_3/` — 93 pliki (w tym `utils/` 28, `model/` 25,
  `bench/` 14, `app/` 9, `configs/` 7, `services/` 5).
- `da3_streaming/` — 20 plików (streaming wideo, konfiguracje, skrypty);
  `.gitmodules` wskazuje submoduł `da3_streaming/loop_utils/salad`
  (nieobecny w paczce).
- `assets/` — 6 plików, ale to one dominują rozmiar: `assets/images/demo320-2.gif`
  18,8 MB, `assets/examples/robot_unitree.mp4` 2,0 MB, przykładowe PNG ok. 1,1 MB.
- `docs/` — 4 pliki; `notebooks/da3.ipynb` — 650 KB.
- Pliki w korzeniu: `README.md`, `LICENSE`, `pyproject.toml`,
  `requirements.txt`, `.gitmodules`, `.pre-commit-config.yaml`, `.flake8`.
- Rozszerzenia: `.py` 98, `.yaml` 12, `.md` 6, `.png` 4, `.txt` 2,
  po jednym `.mp4`, `.gif`, `.cpp`, `.sh`, `.ipynb`, `.toml`.

## Licencje i zależności (zweryfikowane z paczki)

- Kod: Apache-2.0 (pełny tekst w `LICENSE`; `license = { text = "Apache-2.0" }`
  w `pyproject.toml`).
- Wagi: poza paczką, licencja per model według tabeli w README — przed
  jakimkolwiek użyciem komercyjnym zweryfikować konkretny wariant.
- Zależności Pythona mają własne licencje; część (np. gsplat w extras `gs`)
  instalowana wprost z gita.

## Sekrety i treści NSFW

- Pliki sekretopodobne: brak.
- Treści NSFW: nie stwierdzono.

## Wkład do Chat+

Praktycznie żaden dla rdzenia Chat+ (czat Android z lokalnymi modelami
GGUF): inny modal (geometria 3D z obrazów), inny stos (Python/PyTorch/GPU),
brak ścieżki GGUF/Android w paczce, a rozmiar paczki to głównie demo-media.
Ewentualna przyszła funkcja „analiza głębi zdjęcia” wymagałaby osobnego
projektu (konwersja modelu, runtime mobilny, licencja wag) — poza obecnym
zakresem.

## Decyzja

**Odrzucić, priorytet 1/5.** Nie włączać do Chat+. Wrócić do tematu tylko
jeśli pojawi się konkretna funkcja wizji 3D; wtedy osobno ocenić wariant
modelu, jego licencję i możliwość uruchomienia na urządzeniu.
