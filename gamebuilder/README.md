# Game Builder — moduł Chat+

Punkty 1-8 planu MVP z `docs/GAME-BUILDER-SCALENIE.md`: fundament.
Koszt 0 zł, bez kont i zakupów. Kod własny, napisany od zera;
żaden cudzy kod nie jest kopiowany bez zweryfikowanej licencji
(patrz `INTAKE-LICENCJE.md`), komponenty GPL tylko za zaporą IPC/MCP.

## Co tu jest

- `schema/json-ir.schema.json` — wersjonowany schemat **JSON IR**
  (wspólny format projektu: edytor no-code, agenci LLM i walidatory
  edytują JSON IR, eksporter tłumaczy go na sceny Godota).
- `validator.py` — walidator JSON IR, czysty Python stdlib, bez
  zależności: walidacja podstawowa struktury, unikalność id,
  istnienie odwołań, audyt grafu narracyjnego (osiągalność scen
  i zakończeń, ślepe uliczki, cykle), provenance assetów.
- `examples/mala-gra-2d.json` — przykładowy projekt: mała gra 2D
  z grafem wyboru i dwoma zakończeniami.
- `tests/test_validator.py` — testy walidatora (unittest).
- `INTAKE-LICENCJE.md` — status punktu 1 planu (intake licencji):
  co zweryfikowane, co czeka i dlaczego nic nie kopiujemy na ślepo.

## Uruchomienie

```bash
python3 gamebuilder/validator.py gamebuilder/examples/mala-gra-2d.json
python3 -m unittest discover -s gamebuilder/tests -v
python3 gamebuilder/wizard.py --title "Latarnia" --archetype narrative
python3 gamebuilder/gdd.py nowy --title "Latarnia" --brief "Opis gry"
python3 gamebuilder/godot_export.py gamebuilder/examples/mala-gra-2d.json /tmp/latarnia-godot
python3 gamebuilder/godot_export.py --check /tmp/latarnia-godot
python3 gamebuilder/oxg.py pack gamebuilder/examples/mala-gra-2d.json /tmp/latarnia.oxg
python3 gamebuilder/oxg.py verify /tmp/latarnia.oxg
python3 gamebuilder/templates.py list
python3 gamebuilder/audio.py normalize "Spotkanie o 12:30, np. 3,5 km stad."
python3 gamebuilder/audio.py queue gamebuilder/examples/kreator-narracyjna.json
python3 gamebuilder/audio.py synth gamebuilder/examples/kreator-narracyjna.json /tmp/audio
```

Kod wyjścia walidatora: 0 = projekt poprawny (ostrzeżenia dopuszczalne),
1 = błędy blokujące, 2 = nie da się wczytać pliku.

## Zasady formatu JSON IR v1

- `ir_version` — wersja formatu (`"1.0"`); zmiany łamiące podnoszą
  wersję główną, eksporter odrzuca nieznaną wersję główną.
- Projekt ma sceny (`scenes`), węzły logiki (`logic_nodes`),
  assety (`assets`) i `provenance` (pochodzenie treści, w tym AI).
- Scena ma `kind` (`menu`, `level`, `dialogue`, `cutscene`,
  `ending`), opcjonalne `choices` (wybory prowadzące do scen)
  i `next` (przejście liniowe). Scena `ending` kończy rozgrywkę.
- Każdy asset ma `origin` (`placeholder`, `own`, `generated_ai`,
  `licensed`) i `license`; asset `generated_ai` wymaga wpisu
  w `provenance.ai_assets` (bramka wydania, AI Asset Ledger).
- Placeholder-first: gra ma być grywalna na placeholderach przy
  koszcie 0 zł, zanim ktokolwiek zatwierdzi płatną generację
  (`confirmOverUsd`).

- `android/` — punkt 2: szkielet aplikacji Android (Kotlin/Compose,
  podgląd JSON IR, ekran agentów, CI 16 KB).
- `agents/` — punkt 3: role agentów (reżyser, mechanika, narracja,
  QA), pętla prompt → model → walidator → poprawka, mock
  deterministyczny i kontraktowy adapter llama.cpp GGUF
  (patrz `agents/README.md`).
- `gdd.py` + `schema/gdd.schema.json` — punkt 4: 16-sekcyjne GDD,
  generator szkieletu z briefu (draft/todo, zatwierdzenie sekcji to
  bramka człowieka) i walidator kompletności.
- `wizard.py` — punkt 4: Kreator Gier (runner, platformer2d, puzzle,
  narrative; styl i tier) generujący JSON IR na placeholderach,
  przechodzący walidator. Ekran Kreatora w aplikacji Android.
- Walidatory QD w `validator.py`: DAG narracji (dialogue/cutscene),
  wybory niewidoczne śledzone zmienną, QTE fail-forward (każde QTE
  ma ścieżkę porażki), budżety assetów na scenę wg tieru
  (25/50/100/150 MB, `size_mb` assetu).
- `examples/kreator-narracyjna.json`, `examples/gdd-latarnia.json` —
  wyjścia Kreatora i generatora GDD.

- `godot_export.py` — punkt 5: pętla produkcji Godot Tryb 0.
  Eksporter JSON IR → tekstowy projekt Godot 4 (`project.godot`,
  sceny `.tscn`, skrypty GDScript z węzłów logiki i wyborów,
  placeholdery SVG, autoload `GameState` ze zmiennych), Mind Map
  i Smart Assets jako dane JSON IR (`mindmap.json`,
  `smart_assets.json`), manifest z SHA-256 i walidator eksportu
  (pliki, odwołania `ext_resource`, metody połączeń, cele scen,
  hashe). Bez pobierania Godota: eksport tekstowy + walidacja
  struktury; uruchomienie w silniku do weryfikacji na urządzeniu.
- `examples/godot-latarnia/` — przykładowy eksport `mala-gra-2d.json`.

- `preview.py` — punkt 6: interpreter JSON IR (Sandbox Preview):
  sceny, wybory z warunkami (własny parser, bez eval), zmienne
  i efekty `set` (przypisanie/add/toggle; schemat i walidator
  sprawdzają deklaracje zmiennych), QTE fail-forward, wybory
  niewidoczne QD, snapshot/restore i playtest skryptowy CLI.
  Ekran grywalnego podglądu w aplikacji Android (ta sama
  semantyka); osadzony Godot przejmie tę rolę po teście
  urządzenia — interpreter deklaratywnych danych jest zgodny
  z zakazem DCL Google Play.
- `policy.py` — punkt 6: bramka Play AI policy (oznaczenie
  treści AI, zgłaszanie w aplikacji, filtr treści zabronionych,
  log audytu z hashem promptu, provenance assetów AI).
  Filtr słownikowy to placeholder-first, nie klasyfikator ML.

- `oxg.py` — punkt 7: kartridż `.oxg` (ZIP w 100% offline:
  JSON IR, GDD, eksport Godot, provenance, oznaczenie AI, raport
  bramki, manifest SHA-256 każdego pliku), pakowanie
  deterministyczne, weryfikacja integralności (hashe, pliki spoza
  manifestu, path traversal) i bezpieczne rozpakowanie. Bramka
  wydania fail-closed: walidator JSON IR + QD, Play AI policy,
  licencje assetów (brak/nieznana/copyleft blokują), filtr treści,
  kompletność GDD i automatyczny playtest interpretera do
  zakończenia; placeholdery ostrzegają (`--strict-placeholders`
  blokuje przed publikacją).
- `templates.py` — punkt 7: 5 szablonów Tier 1–2 z Kreatora
  (narracyjna noir, platformer 2D, runner, puzzle, narracyjna 3D),
  każdy przechodzi bramkę i pakuje się do `.oxg`. W repo leżą
  tekstowe manifesty `examples/szablony/*.oxg-manifest.json`;
  paczki .oxg to binarki ZIP, generowane lokalnie
  (`templates.py pack <id> <plik.oxg>`), nie idą przez push tekstowy.

- `audio.py` — punkt 8: audio lokalne. Normalizacja tekstu PL
  pod TTS (liczby słownie, daty ISO, godziny, skróty, jednostki,
  interpunkcja pauzowa), kolejka dialogów z JSON IR (pole
  `dialogue` sceny albo opis scen dialogue/cutscene/ending;
  etykiety wyborów tylko na życzenie), mock TTS generujący
  deterministyczny WAV ciszy (placeholder-first) i manifest
  z hashami/provenance. Adaptery kontraktowe Piper/Kokoro/
  Chatterbox odmawiają syntezy do czasu intake licencji i bez
  lokalnej binarki/modelu — nic nie pobieramy; Piper (GPL-3.0
  deklarowane) wyłącznie proces zewnętrzny za zaporą IPC.
  Rejestr zgód głosowych fail-closed: głos syntetyczny bez zgody,
  klonowany/nagrany tylko z ważną zgodą o zakresie
  synthesis/cloning/commercial (sprawdzaną przed pierwszą
  syntezą paczki); schemat JSON IR ma `voices` i `dialogue`,
  walidator wymaga `consent_ref` dla głosów osób.
  `examples/audio-manifest-narracyjna.json` — manifest mocka
  dla przykładu Kreatora (same WAV-y generowane lokalnie).
- `android/.../AudioContract.kt` — punkt 8: kontrakt odtwarzania
  Oboe (kwestie, głosy, zgody, silnik cichy placeholder);
  zależność Oboe/NDK po intake i teście na urządzeniu (16 KB).

## Następny punkt

Punkt 9 planu: pionowy wycinek narracyjny (jeden rozdział
szablonu na Godocie, treść poza publicznym repo).
Eksport Android/Web z Godota i przebudowa APK czekają na
środowisko/urządzenie; paczka `.oxg` jest gotowa offline.
