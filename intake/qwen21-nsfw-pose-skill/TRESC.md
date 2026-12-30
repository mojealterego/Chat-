# qwen21-nsfw-pose-skill — inwentaryzacja paczki ZIP

> Tylko odczyt listy ZIP i wybranych plików tekstowych przez `run-sandboxed`. Nie wykonywano kodu, nie rozpakowywano paczki, nie otwierano obrazów. Priorytet: skala 1–5, 5 = najwyższy.

## Metadane

| Pole | Wartość |
|---|---|
| Plik źródłowy | `qwen21-nsfw-pose-skill-main.zip` |
| SHA-256 | `a204d26a0a87ef46c67a1a8879afad86192893033da6ce7473817668302ca7c2` |
| Rozmiar ZIP | 37 703 516 B (35,96 MiB) |
| Wpisy ZIP | 164 (150 plików, 14 katalogów) |
| Rozmiar po rozpakowaniu (z listy ZIP) | 39 447 148 B (37,62 MiB) |
| Współczynnik kompresji | 1,05 (dominują już skompresowane obrazy) |
| Korzeń w ZIP | `qwen21-nsfw-pose-skill-main/` |
| Bezpieczeństwo archiwum | Brak ścieżek absolutnych, `..` (zip-slip) i symlinków; brak oznak bomby ZIP |
| Pliki wykonywalne / skrypty | Brak binariów; 10 × `.py` w `scripts/` |
| Sekrety (tylko nazwy) | Brak plików o nazwach wskazujących na sekrety |

## Co to jest

„Skill" agenta (instrukcja `SKILL.md`, 24 502 B) wraz z recepturą generowania obrazów lokalnym modelem Qwen-Image 2.1 w ComfyUI: struktura promptów, workflow ComfyUI (JSON), biblioteka póz 3D (JSON + miniatury WebP), skrypty pomocnicze (m.in. `doctor.py` — samokontrola środowiska, `qwen_pose_test.py`, `run_pose_transfer.py`, `validate_package.py`) oraz przykładowe obrazy i metadane workflow. Według README zestaw modeli to ok. 16 GB i wymaga GPU klasy desktopowej (min. 12 GB VRAM zalecane) — poza zakresem telefonu.

**NSFW:** paczka jest wprost ukierunkowana na generowanie obrazów NSFW; zawiera przykładowe obrazy oznaczone w README jako zawierające nagość (18+) oraz prompty o tym charakterze. Obrazów nie otwierano ani nie opisywano.

## Licencja (zweryfikowana w pliku)

`LICENSE` (11 341 B) — **Apache License 2.0**. Uwaga: licencja paczki nie rozstrzyga praw do dołączonych przykładowych obrazów pochodzących od zewnętrznych autorów (README wskazuje źródła Civitai) ani do wag modeli/LoRA, których w paczce nie ma (są pobierane osobno).

## Główne katalogi

- `pose_library/` — 110 plików, 1 964 382 B (definicje póz JSON i miniatury)
- `downloads/` — 7 plików, 23 407 878 B (przykładowe obrazy i metadane workflow; największy plik paczki: obraz JPG 10 853 767 B)
- `references/` — 6 plików, 13 891 709 B (obrazy/GIF referencyjne)
- `scripts/` — 10 plików `.py`, 63 082 B
- `prompts/` — 6 plików, 4 043 B
- `workflows/` — 3 pliki JSON ComfyUI, 46 174 B
- `install/` — 1 plik (`setup.md`), 9 899 B
- Korzeń (6 plików, 58 961 B): `SKILL.md`, `README.md`, `README.en.md`, `CHANGELOG.md`, `LICENSE`, `.gitignore`
- `.github/` — 1 plik workflow walidacji

Rozszerzenia: `.json` ×65, `.webp` ×55, `.py` ×10, `.md` ×5, `.png` ×4, `.jpg` ×3, `.gif` ×2, pozostałe pojedyncze.

## Wkład do Chat+ (Android, czat, lokalne modele GGUF)

Bezpośredni: żaden — generowanie obrazów modelem ~16 GB w ComfyUI na GPU nie przenosi się na czat Android z lokalnym GGUF, a zasoby NSFW są nie do przyjęcia w aplikacji sklepowej. Pośrednio użyteczne jako wzorce (do własnego napisania, bez kopiowania zasobów): format „skill" z instrukcją dla agenta, skrypt samokontroli środowiska (`doctor`) raportujący braki wraz z podpowiedziami naprawy, walidacja paczki przed użyciem oraz deklaratywny opis póz/workflow w JSON, gdyby Chat+ kiedyś dostał opcjonalny, zewnętrzny backend obrazów (SFW).

## Decyzja i priorytet

- **Decyzja: odrzucić** (zasoby i prompty NSFW oraz obrazy osób trzecich nie wchodzą do Chat+; ewentualne wzorce `doctor`/walidacji napisać samodzielnie)
- **Priorytet: 1/5**
