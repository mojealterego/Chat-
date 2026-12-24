# GameDev Agent Skills w Chat+

## Zakres

Dostarczone archiwum zawiera 82 wyspecjalizowane skills i jeden router (83 pliki SKILL.md łącznie), obejmujące 12 rodzin silników i dyscyplin. Oryginalny walidator upstream zakończył się wynikiem PASS: 83 pliki i poprawne powiązania katalogu. Zestaw ma licencję Apache-2.0.

Źródło: https://github.com/gamedev-skills/awesome-gamedev-agent-skills  
Wersja archiwum: stan dostarczonego pliku awesome-gamedev-agent-skills-main.zip; nie jest to deklaracja najnowszego upstream release.

## Routing w Chat+

1. Rozpoznaj silnik istniejącego projektu na podstawie plików projektu i lockfile. Nie migruj wersji bez polecenia.
2. Dla całej nowej gry wybierz workflow game-loop; dla pojedynczej funkcji wybierz najbliższy skill specjalistyczny.
3. Dla istniejącej gry użyj jej istniejącego silnika, nie twórz równoległego projektu.
4. Czytaj tylko potrzebny skill i wymagane referencje.
5. Kod generowany przez skrypty traktuj jako nieufny do momentu przeglądu i testów.
6. Nie instaluj MCP, pluginów, silników ani zależności automatycznie.
7. Testuj build i zachowanie w docelowym środowisku; odnotuj ograniczenia, których nie udało się zweryfikować.

## Katalog

| Rodzina | Liczba | Zakres |
|---|---:|---|
| Router | 1 | Wybór silnika i specjalizacji |
| Godot | 16 | GDScript/C#, sceny, fizyka, UI, audio, multiplayer, eksport |
| Unity | 9 | C#, Input System, fizyka, animacja, Tilemap, build |
| Unreal | 6 | C++, Blueprints, Enhanced Input, AI, Niagara, packaging |
| Web engines | 7 | Phaser, PixiJS, three.js, browser playtests |
| Other engines | 12 | Bevy, Defold, LÖVE, pygame, Roblox |
| Ebitengine | 1 | Go, 2D gameplay, input, rendering, tests |
| Disciplines | 16 | AI, audio, visuals, assets, UI/UX, performance, physics, shaders |
| Genres | 9 | RPG, FPS, platformer, roguelike, puzzle i inne |
| Workflows | 6 | Game Loop, prototyping, game jam, docs, Steam, itch.io |
| **Razem** | **83** | **82 skills + router** |

## Zastosowanie w projektach Chat+

- The Better Narrative: visual-novel, dialogue-systems, save-systems, game-ui-ux, game-loop, performance-optimization.
- Gra dla par na Androida: puzzle, card-game lub wybrany genre skill, plus Androidowy workflow docelowego silnika.
- AI Game Factory: router, game-loop, prototype-fast, game-docs, create-game-assets, game-ai i odpowiedni skill silnika.

Dobór skillów jest zależny od rzeczywistego silnika i struktury konkretnego repozytorium. Nie wolno zakładać, że wszystkie projekty używają tego samego silnika.

## Ograniczenia importu

W tym commicie integrowany jest routing i kontrakt użycia. Nie skopiowano całego upstream drzewa 355 plików: zawiera ono binarne assety, skrypty pomocnicze i narzędzia wydawnicze, które wymagają osobnego przeglądu. Pełny import źródeł skills musi zachować licencję Apache-2.0, NOTICE, pochodzenie i testy upstream. Ten katalog nie oznacza, że wszystkie 82 skills są już fizycznie zainstalowane jako aktywne narzędzia Chat+.

## Bezpieczeństwo

Skills są instrukcjami i kodem pomocniczym, nie uprzywilejowanym komponentem systemowym. Zewnętrzne polecenia, skrypty instalacyjne, pobieranie zależności, publikacja i modyfikacja plików wymagają jawnej zgody użytkownika i ograniczenia do workspace projektu.

## Nazwy skillów objętych archiwum

- **Router:** router.
- **Godot (16):** godot-2d-movement, godot-3d-essentials, godot-animation, godot-audio, godot-csharp, godot-export, godot-gdscript, godot-gdscript-headless-testing, godot-multiplayer, godot-nodes-scenes, godot-physics, godot-resources, godot-shaders, godot-signals-groups, godot-tilemap, godot-ui-control.
- **Unity (9):** unity-animation, unity-build-pipeline, unity-build-size, unity-csharp-scripting, unity-input-system, unity-navmesh, unity-physics, unity-scriptableobjects, unity-tilemap-2d.
- **Unreal (6):** unreal-behavior-trees, unreal-blueprints, unreal-cpp-gameplay, unreal-enhanced-input, unreal-niagara, unreal-packaging.
- **Web (7):** phaser-arcade-physics, phaser-core, pixijs-rendering, threejs-gltf-loading, threejs-materials-lighting, threejs-scene-setup, web-game-playtest.
- **Other engines (12):** bevy-ecs, defold-core, love2d-core, pygame-core, roblox-characters, roblox-datastores, roblox-luau, roblox-networking, roblox-physics, roblox-simulator-economy, roblox-studio-workflow, roblox-ui.
- **Ebitengine (1):** ebitengine-game.
- **Disciplines (16):** ai-behavior-trees-utility-ai, audio-design, camera-systems, create-game-assets, dialogue-systems, game-ai, game-feel, game-ui-ux, game-visuals, input-systems, level-design, performance-optimization, physics-tuning, procedural-gen, save-systems, shader-programming.
- **Genres (9):** card-game, fps-shooter, platformer, puzzle, roguelike, rpg, survival-crafting, tower-defense, visual-novel.
- **Workflows (6):** game-docs, game-jam, game-loop, itch-publish, prototype-fast, steam-publish.

## Safe archive import (new)

The uploaded 355-file pack is not copied into the Android APK or executed as code. Chat+ now includes a deterministic validator/importer for the complete upstream pack:

- `tools/gamedev_skill_pack.py` validates the Apache-2.0 license, exactly 83 skill frontmatters (router + 82 skills), unique names, UTF-8, paths, symlinks, special files, encrypted entries and archive resource limits.
- It computes SHA-256 for each imported file, writes into a fresh staging directory, refuses overwrite, and installs all content with non-executable permissions.
- Skill instructions and their referenced scripts remain untrusted data. The importer does not run scripts, install MCP servers, or grant access to repositories.

Run validation:

```bash
python3 tools/gamedev_skill_pack.py /path/to/awesome-gamedev-agent-skills.zip
```

Install as an isolated local skill pack:

```bash
python3 tools/gamedev_skill_pack.py /path/to/awesome-gamedev-agent-skills.zip \
  --install-to ~/.local/share/chatplus/agent-skills/gamedev
```

The importer and its tests are implemented. The exact user-supplied archive has not yet been imported into the Chat+ repository, so the 355 source files are not marked as physically integrated.
