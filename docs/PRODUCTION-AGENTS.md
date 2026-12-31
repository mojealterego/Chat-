# Production Agents — Cinema Studio i Game Builder

## Status

Implementacja kontraktu planowania produkcji została dodana do
`chatcore/production_agents.py`. Jest to warstwa orkiestracji i bramek,
nie generator obrazu, wideo ani gry.

## Zakres

### Cinema Studio

Showrunner, scenarzysta, storyboard, character director, location designer,
cinematographer, avatar/video director, animation director, voice director,
sound designer, editor, VFX/compositing, colorist, continuity supervisor,
localization director, Cinema QA i Cinema Release Manager.

Każdy klip generowany przez przyszły adapter ma limit 30 sekund. Cały projekt
filmu ma limit 7200 sekund. Montaż dłuższego filmu odbywa się z wielu
zweryfikowanych klipów i artefaktów timeline, nigdy jako niekontrolowana
jednorazowa generacja.

### Game Builder

Game Director, Narrative Director, Systems Designer, Level Designer,
Character Designer, World Builder, NPC AI Designer, Gameplay Programmer,
Engine Adapter, Technical Artist, Game Audio Director, UI/UX Designer,
Playtest Agent, Performance Agent, Accessibility Agent, Game QA i Game
Release Manager.

## Kontrakt

`ProductionOrchestrator` zapewnia:

- deterministyczny katalog ról i zależności;
- statusy `PENDING/BLOCKED/READY/RUNNING/REVIEW/DONE`;
- blokadę pracy przed spełnieniem zależności;
- bramki człowieka dla generowania, montażu i wydania;
- obowiązkowy artefakt przed akceptacją;
- odrzucenie identyfikatorów artefaktów zawierających ścieżki;
- limit filmu 2 godziny i limit klipu 30 sekund;
- walidację kompletności grafu ról.

Moduł nie udaje wykonania renderu ani inferencji. Konkretne generatory,
renderery, silniki i usługi będą podłączane przez istniejący
`chatcore.AgentRuntime` i MCP.

## Weryfikacja

Lokalny test kontraktu:

```text
python3 -m unittest -v chatcore/tests/test_production_agents.py
9/9 PASS
```

Android, prawdziwy model, renderer, urządzenie i HIL nie są częścią tego
etapu i pozostają NOT_RUN.
