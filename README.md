*This project has been created as part of the 42 curriculum by rshikder and lbordana.*

# Pac-Man: Ghosts! More ghosts!

## Description

**Pac-Man: Ghosts! More ghosts!** is a complete, playable recreation of the classic arcade game written in Python with an object-oriented architecture and a Pygame graphical interface. The goal is to provide a faithful Pac-Man experience with configurable levels, an external maze generator, persistent highscores, a polished menu/game/end-screen flow, and a cheat mode that makes peer review easier.

The game follows the loop: **Main Menu -> Play -> Win or Lose -> Enter name for highscore -> Back to Main Menu**.

Main features:

- Configuration through a JSON file with comments (game parameters, difficulty per level, scoring, lives, and seed).
- Maze generation through the assigned external **A-Maze-ing** package (`mazegenerator`), used as-is in non-perfect mode (`perfect=False`).
- Cell-based player movement with buffered turns, scoring, power pellets, lives, level timers, and progression across configured levels.
- Four ghost personalities (`chaser`, `ambusher`, `unpredictable`, `wanderer`), frightened/flee behaviour, and delayed respawning.
- Persistent top-10 highscores stored in JSON, with player name validation and a dedicated leaderboard screen.
- Graphical menus and views: main menu, in-game HUD, pause menu, settings, commands/help, leaderboard, and victory/game-over screens with name entry.
- Intro cinematic, sound effects/music, configurable resolution, fullscreen, sound level, and cinematic toggle.
- Cheat mode with invincibility, ghost freeze, speed boost, extra lives, level skip, power-up, and extra time.
- Explicit error handling for configuration, highscore files, and maze generation so failures produce clear messages instead of crashing.

## Instructions

### Requirements

- **Python 3.13 or later** (declared in `pyproject.toml`; the subject minimum is Python 3.10).
- **`uv`** is recommended for dependency management and is used by the `Makefile`.
- The assigned `mazegenerator` wheel is included at `mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl`.
- A graphical display and audio support for Pygame (SDL).

### Installation

From the repository root:

```sh
make install
```

This runs `uv sync` and installs the bundled `mazegenerator` wheel. The manual equivalent is:

```sh
uv sync
```

### Execution

Run these commands from the repository root (assets and `config.json` are loaded with paths relative to it):

```sh
make run
```

or directly:

```sh
uv run python3 pac-man.py config.json
# or, inside the project virtual environment:
python3 pac-man.py config.json
```

The current UI loads the configuration from `config.json` in the repository root and the highscores from `highscores.json`.

### Makefile commands

| Target | Purpose |
|---|---|
| `make install` | Install project dependencies and the local `mazegenerator` wheel. |
| `make run` | Launch the game with `config.json`. |
| `make debug` | Launch the game under `pdb`. |
| `make package` | Build a standalone game folder and platform-specific itch.io ZIP with PyInstaller. |
| `make clean` | Remove Python caches and test/type-check caches. |
| `make lint` | Run `flake8` and `mypy` with the required non-strict flags. |
| `make lint-strict` | Run `flake8` and `mypy --strict`. |

### Controls

| Context | Input | Action |
|---|---|---|
| Main menu | Mouse click | Play, Leaderboard, Settings, Exit |
| Gameplay | Arrow keys | Move up, down, left, or right |
| Gameplay | `Escape` | Pause/resume |
| Pause menu | Mouse click | Continue, Commands, Cheats: On/Off, Exit to menu |
| Pause menu (cheat mode ON) | `1` | Toggle invincibility |
| Pause menu (cheat mode ON) | `2` | Toggle ghost freeze |
| Pause menu (cheat mode ON) | `3` | Toggle speed boost |
| Pause menu (cheat mode ON) | `4` | Add an extra life |
| Pause menu (cheat mode ON) | `5` | Skip the current level |
| Pause menu (cheat mode ON) | `6` | Activate the power-up (edible ghosts) |
| Pause menu (cheat mode ON) | `7` | Add a large amount of remaining level time |
| Name entry | Letters/digits, `Backspace`, `Enter` | Edit and confirm the player name |
| Intro cinematic | `Escape` | Skip to the end of the cinematic |
| Settings | `<` / `>` and `Apply` | Change resolution, fullscreen, sound, and cinematics |

Cheat keys work only while cheat mode is enabled from the pause menu. A run that uses cheat mode is excluded from the leaderboard.

## Packaging for itch.io

Install the project dependencies, including the packaging tool:

```sh
make install
make package
```

The root-level `pacman.spec` is the PyInstaller build specification, and
`package.py` runs it and creates an upload-ready ZIP in `dist/`. The build
includes the default `config.json` and the game's assets. Extract the ZIP and
launch `Pacman` (`Pacman.exe` on Windows). The executable also accepts an
optional configuration file path. Highscores and interface settings are saved
beside the game.

Build on the operating system you intend to distribute for; PyInstaller does
not cross-compile between Windows, macOS, and Linux. Test the extracted ZIP on a
machine without the development environment, then upload the matching
`Pacman-<platform>-<architecture>.zip` to itch.io as a downloadable build.
The ZIP is generated output and is not committed; the source, spec, and build
script are in the repository so the package can be regenerated.

## Configuration

### Game configuration (`config.json`)

The game is configured by a JSON file passed at launch (`config.json` in the repository root). `ConfigParser` extends standard JSON with **whole-line comments**: lines whose first non-whitespace characters are `#` or `//` are ignored. Standard JSON rules apply elsewhere (no trailing commas or inline comments).

Unknown keys are ignored. Missing, wrongly typed, or out-of-range values fall back to safe defaults and log a warning. A missing/unreadable file, invalid JSON, or a non-object top level raises a clean `ConfigError`.

#### Top-level keys and defaults

| Key | Type / accepted range | Default | Description |
|---|---|---|---|
| `highscore_filename` | Non-empty string | `"highscores.json"` | Highscore filename setting. |
| `seed` | Integer, `1` to `2^31 - 1` | `42` | Seed used to generate the first level; later levels are generated randomly. |
| `lives` | Integer, `1` to `99` | `3` | Starting player lives. |
| `points_per_pacgum` | Integer, `0` to `1,000,000` | `10` | Points awarded for a normal pacgum. |
| `points_per_super_pacgum` | Integer, `0` to `1,000,000` | `50` | Points awarded for a super-pacgum. |
| `points_per_ghost` | Integer, `0` to `1,000,000` | `200` | Points awarded for eating an edible ghost. |
| `levels` | Array of at least `10` objects | Ten default levels | Level definitions, from first to last. Short or missing arrays are padded with default levels; there is no maximum. |

#### Per-level keys and defaults

| Key | Type / accepted range | Default | Description |
|---|---|---|---|
| `width` | Integer, `5` to `50` | `15` | Maze width in cells. |
| `height` | Integer, `5` to `50` | `15` | Maze height in cells. |
| `ghost_speed` | Number, `0.1` to `5.0` | `1.0` | Ghost movement speed multiplier. |
| `level_max_time` | Integer, `5` to `3600` | `90` | Time limit for the level in seconds. |
| `ghost_count` | Integer, `1` to `10` | `2` | Number of ghosts for the level. The generated maze exposes 8 ghost start positions (four corners plus four edge midpoints), so usable values are `1`–`8`. |

If `levels` is missing, empty, or not an array, ten default levels are created. If fewer than ten levels are supplied, default levels are appended to reach the required minimum. If a level entry is not an object, that entry is replaced by default settings. Any number of levels above ten is accepted.

Example:

```json
{
  "highscore_filename": "highscores.json",
  "seed": 42,
  "lives": 3,
  "points_per_pacgum": 10,
  "points_per_super_pacgum": 50,
  "points_per_ghost": 200,
  "levels": [
    {"width": 11, "height": 11, "ghost_speed": 1.0, "level_max_time": 120, "ghost_count": 2},
    {"width": 13, "height": 13, "ghost_speed": 1.05, "level_max_time": 115, "ghost_count": 2}
  ]
}
```

### Interface settings (`interface_settings.json`)

UI preferences are stored separately so that changing the window or audio does not modify the game rules. `InterfaceSettings` reads this file at startup; if it is missing or malformed, it is rewritten with the fallback values below.

| Key | Type | Fallback default | Description |
|---|---|---|---|
| `resolution` | `[width, height]` | `[1440, 1080]` | Window resolution. |
| `sound` | Integer, `0` to `10` | `10` | Sound/music volume level. |
| `cinematics` | Boolean | `true` | Whether the intro cinematic is played. |
| `fullscreen` | Boolean | `false` | Whether the window starts in fullscreen mode. |

The Settings screen lets the player change these values; pressing **Apply** writes the file and recreates the display.

## Highscore

The highscore system is implemented by `HighscoreTable` in `src/highscores.py` and stores data in a JSON array at `highscores.json` by default. Each entry has the form `{"name": "Player", "score": 1230}`.

How it works:

- **Loading:** `HighscoreTable` loads the file when constructed (at game end and when opening the leaderboard). A missing file simply yields an empty table; `OSError`, `UnicodeDecodeError`, or `JSONDecodeError` is logged and also yields an empty table.
- **Validation:** Only JSON lists are accepted. Each element must be an object with a string `name` and a non-negative integer `score`; invalid elements are ignored and logged.
- **Name sanitization:** Names keep only ASCII letters, digits, and spaces, are stripped and truncated to `10` characters, and fall back to `"Player"` if empty. This matches the subject rule (max 10 characters, alphanumeric and spaces only).
- **Ranking:** Entries are sorted by score in descending order, keeping at most the top `10`. A new score qualifies when the table has fewer than 10 entries or when it is strictly greater than the current 10th score.
- **Saving:** `HighscoreTable.save()` writes to a temporary file in the same directory and replaces the target with `os.replace()` after the write succeeds. This atomic replacement prevents a partial or corrupted file if the process is interrupted. Save errors are logged and reported as a `bool` instead of crashing.
- **Game flow:** At victory or game over, the `Final` view prompts for a name (up to 10 characters, `Backspace` to edit, `Enter` to confirm), saves the score if it qualifies, and offers the leaderboard and return-to-menu buttons. If cheat mode was used during the run, the score is not recorded and a message explains why. The main menu's Leaderboard screen displays the stored top 10.

This approach was chosen because it is simple, readable, dependency-free, and easy to inspect during peer review. JSON is sufficient for ten records, the file persists naturally on disk, and validation plus atomic writes make the system robust against missing, malformed, or unwritable files.

## Maze Generation

Maze generation uses the assigned external **A-Maze-ing** package (`mazegenerator`) without modifying it. The package is vendored as the wheel `mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl` and declared in `pyproject.toml`; `src/maze_loader.py` contains the adapter.

How the package is used:

- `MazeGeneration.build_once()` calls `mazegenerator.MazeGenerator(size=(width, height), perfect=False, seed=seed)` and captures/suppresses the package's stdout.
- `perfect=False` produces the loops/corridors required for Pac-Man gameplay rather than a perfect maze.
- The returned integer grid is decoded into a `Maze`. Each cell is a bitmask of blocked directions: `NORTH = 1`, `EAST = 2`, `SOUTH = 4`, `WEST = 8`.
- The loader validates that dimensions match, every cell is an integer between `0` and `15`, neighbouring wall data is consistent, and all open cells are reachable from the player start (connectivity is checked with BFS).
- Invalid output, a missing package, a disconnected maze, or any generator exception is wrapped in `MazeGenerationError`.
- The first level is generated with the configured `seed` (default `42`); subsequent levels request random seeds from the session's shared `random.Random` generator. When no fixed seed is supplied, the loader tries up to three random seeds before raising `MazeGenerationError`.
- If creating a subsequent level fails, `GameSession` catches the error, stores the message in `session.error`, and ends the run cleanly rather than leaving the UI waiting on a broken level.

Conventions derived from the generated maze:

- The player starts at the nearest open cell to the centre of the walled `42` pattern (or the geometric centre for a maze without blocked cells).
- Super-pacgums are placed at the nearest open cells to the four corners.
- Ghost starts are the nearest open cells to the four corners and the four edge midpoints, giving up to eight possible spawn points; the level's `ghost_count` selects how many are used and assigns their personalities in order.

## Implementation

### Game engine and rules

- **Entities and movement:** `Player` and `Ghost` move on the cell grid. The player stores a `direction` and a `desired` direction, so key presses are remembered and applied as soon as the turn is possible. The player starts each level stationary and cannot enter walls.
- **Per-level simulation:** `Game` owns the maze, player, ghosts, collectibles, score, lives, timer, power-up state, cheats, and RNG. `GameState` distinguishes `PLAYING`, `PAUSED`, `LEVEL_WON`, `GAME_OVER`, and `VICTORY`.
- **Timing and collision safety:** `Game.update(dt)` clamps frames to `0.25` seconds and slices them into substeps of at most `0.05` seconds (and at most half of the fastest movement interval). This avoids tunnelling and keeps behaviour stable after slow frames or debugger pauses. Collisions compare interpolated sprite positions using a hitbox threshold of `0.3` cells.
- **Movement speeds:** The base player interval is `0.30` seconds per cell and the base ghost interval is `0.37` seconds per cell. A level's `ghost_speed` divides the ghost interval, frightened ghosts move slower by a factor of `1.55`, and the speed-boost cheat divides the player interval by `1.5`.
- **Pacgums and power-ups:** All open cells except the player start and super-pacgum cells receive pacgums. Super-pacgums are placed at the four corners (nearest open cells). Eating one awards its points and activates an 8-second power-up that makes non-respawning ghosts frightened and edible.
- **Scoring and lives:** Pacgums, super-pacgums, and edible ghosts award the configured points. Losing a life resets the player, ghosts, power-up, and level timer; at zero lives the state becomes `GAME_OVER`. Reaching the time limit also costs a life and restarts the level timer while lives remain.
- **Level flow:** Clearing every collectible wins the level. `GameSession` keeps score and lives across levels, wins the game after the last configured level, and records a `VICTORY`. If a later level cannot be generated, it stores the error and ends the run cleanly.
- **Ghost AI:** `Ghost` uses breadth-first search (BFS) over the maze's corridors to find shortest paths. Four personalities are assigned in order: `chaser` (BFS toward the player), `ambusher` (BFS toward a point up to four cells ahead of the player), `unpredictable` (30% random move, otherwise BFS toward the player), and `wanderer` (75% random move, otherwise BFS toward the player). Frightened ghosts choose a move that increases distance from the player, with random tie-breaking. Eaten ghosts return to their corner, wait 7 seconds, and respawn; ghosts also leave their corners with a 2-second stagger.
- **Cheat mode:** A single shared `Cheats` instance persists across all levels of a run. It supports invincibility, ghost freeze, speed boost, extra life, level skip, power-up activation, and extra time. Any use marks the run as cheated so it cannot enter the leaderboard.

### Rendering and user interface

- The game uses **Pygame** for windows, input, drawing, fonts, images, and sound. `Window` in `src/interface/visualizer.py` initializes the display, optionally plays `intro.mp4` through `pyvidplayer2`, and dispatches custom events between views.
- Each screen is a `View` subclass (`Menu`, game view `Game`, `Settings`, `Leaderboard`, `Commands`, `Final`, `Cinematics`). Views use Python generators to yield one frame per loop iteration, and custom `ViewAction`/`ButtonAction` enums provide event identifiers.
- The game view draws the maze, pacgums/super-pacgums, animated Pac-Man, animated ghosts, HUD (score, lives, level, remaining time), and pause menu. `Scaling` converts percentages of the current surface into pixel positions, sizes, and font scales, and `MenuButton`/`Button` implement clickable menu controls.
- Assets are loaded relative to `src/interface/assets`: fonts, sounds, background/footer images, the intro video, and the minimal sprite sets used for faces, items, Pac-Man, map tiles, and ghost animations.
- `InterfaceSettings` loads and saves display/audio preferences independently from the game configuration.

### Error handling and code quality

- Configuration errors raise `ConfigError` with readable messages; invalid individual values fall back to defaults with logging.
- Highscore reading and writing tolerate missing, malformed, and unwritable files; writes use an atomic temporary-file replacement.
- Maze generation failures are wrapped in `MazeGenerationError`, and malformed or disconnected mazes are rejected after validation.
- All functions and classes have PEP 257 docstrings, all code is type-hinted, and the `Makefile` provides `lint` and optional `lint-strict` targets using `flake8` and `mypy`.

## General Software Architecture

The code is split into a reusable game engine, a presentation layer built on Pygame, and persistence/configuration helpers. The engine has no dependency on Pygame; the UI reads the `GameSession` and forwards player input to it.

```text
pac-man.py
└── Window (src/interface/visualizer.py)
    ├── Cinematics
    ├── Menu
    ├── Settings ──► Commands
    ├── Leaderboard ──────────────► HighscoreTable (src/highscores.py)
    ├── Game view (src/interface/views/game.py)
    │   ├── Commands
    │   ├── Final ────────────────► HighscoreTable
    │   └── GameSession (src/session.py)
    │       ├── Config (src/config.py)
    │       ├── MazeGeneration (src/maze_loader.py) ──► mazegenerator (external)
    │       ├── shared Cheats (src/cheats.py)
    │       └── Game (src/game.py), one per level
    │           ├── Maze / Direction (src/maze.py)
    │           ├── Player (src/entities.py)
    │           ├── Ghost (src/ghost.py)
    │           └── Cheats / Cheat (src/cheats.py)
    └── InterfaceSettings (src/config.py) ──► interface_settings.json
```

### Main modules and classes

| Module | Responsibilities |
|---|---|
| `pac-man.py` | Entry point: creates the `Window` and launches the application. |
| `src/config.py` | `ConfigParser`, `Config`, `LevelConfig`, `ConfigError`, and `InterfaceSettings`: JSON-with-comments loading, validation, defaults, and UI preference persistence. |
| `src/maze.py` | `Maze`, `Direction`, and `MazeError`: wall-grid representation, movement checks, connectivity check, and start/collectible position calculations. |
| `src/maze_loader.py` | `MazeGeneration` and `MazeGenerationError`: adapter/validator around the external `mazegenerator` package. |
| `src/entities.py` | `Player`: cell-based movement with buffered direction changes. |
| `src/ghost.py` | `Ghost`: BFS pathfinding, personality behaviours, frightened/flee mode, and respawn timers. |
| `src/game.py` | `Game` and `GameState`: per-level rules, collisions, scoring, power-up, timer, and win/loss states. |
| `src/session.py` | `GameSession` and `MazeFactory`: multi-level run orchestration, first-level seed vs. random later levels, score/life carry-over, shared cheats, and next-level error handling. |
| `src/cheats.py` | `Cheat` enum and `Cheats` dataclass: available cheat actions and run-wide cheat flags. |
| `src/highscores.py` | `HighscoreEntry`, `HighscoreTable`, `sanitize_name`, `is_valid_score`: persistent top-10 table with validation and atomic saving. |
| `src/interface/visualizer.py` | `Window`: display initialization, intro cinematic, global event dispatch, and view switching. |
| `src/interface/views/` | `View` base plus `Menu`, game view `Game`, `Settings`, `Leaderboard`, `Commands`, `Final`, and `Cinematics`. |
| `src/interface/buttons.py` | `Button` and `MenuButton`: reusable clickable menu controls. |
| `src/interface/tools/scales.py` | `Scaling`: percentage-based positions, sizes, and font scaling for the current surface. |
| `src/interface/actions/` | `ViewAction` and `ButtonAction` enums: custom Pygame event identifiers. |

### Relationships and data flow

- `Window` owns the Pygame surface and runs views. Menu and UI buttons post `ViewAction` events; `Window` reacts by opening the matching view.
- The game view is the boundary between UI and engine. Each frame it calls `session.update(dt)`, sends arrow-key requests with `session.set_direction(...)`, toggles pause with `session.toggle_pause()`, and enables/applies cheats through `session.toggle_cheat_mode()` and `session.apply_cheat(...)`. The UI never changes scores, lives, or collisions directly.
- `GameSession` owns one `Game` per active level, preserves score and lives when replacing it, and owns the single `Cheats` object shared by all levels. `default_maze_factory` injects the external `MazeGeneration` adapter, which keeps the session testable/replaceable through its `maze_factory` parameter.
- `Game` composes a `Maze`, one `Player`, a list of `Ghost` objects, collectible sets, and the shared `Cheats`. `HighscoreTable` is used by the `Final` and `Leaderboard` views; `Final` creates the table and saves qualifying scores after name entry.
- `src/game.py::Game` is the engine simulation class, while `src/interface/views/game.py::Game` is the Pygame view that renders and drives it; they are intentionally separate classes in separate layers.
- Configuration is parsed once per game view into validated dataclasses, while `InterfaceSettings` is a class-level cache loaded by `Window` and used by views for resolution, sound, fullscreen, and cinematic preferences.

## Resources

### References

Classic and technical references related to the project (keep the ones actually used and add any others):

- **Pac-Man — Wikipedia:** <https://en.wikipedia.org/wiki/Pac-Man> — history, rules, characters, and arcade background.
- **The Pac-Man Dossier:** <https://pacman.holenet.info/> — detailed analysis of the original maze, ghost behaviours, and game mechanics.
- **Pygame documentation:** <https://www.pygame.org/docs/> — display, event, font, surface, image, mixer, and timing APIs.
- **pyvidplayer2:** <https://github.com/anrayliu/pyvidplayer2> — intro video playback.
- **Python typing documentation:** <https://docs.python.org/3/library/typing.html> — type hints used throughout the project.
- **mypy documentation:** <https://mypy.readthedocs.io/> — static type checking, including `--strict`.
- **Flake8 documentation:** <https://flake8.pycqa.org/> — style and lint checks.
- **Assigned A-Maze-ing package:** `mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl` — external maze generator used by the project.

<!-- TODO(team): remove references that were not actually consulted, add missing ones (articles, tutorials, videos, peer discussions), and keep the list in a consistent citation format. -->

### Use of AI

<!-- TODO(team): confirm this declaration, add/remove tools and tasks, and make sure it matches the AI-use rules in the subject. -->

- **Repository maintenance tasks:** Cline (AI coding assistant) was used with file editor (act mode). This include:
  - resolving `flake8` and `mypy` issues;
  - added missing docstrings to match the project's requirements.
  - auditing asset references under `src/interface/assets/` and removing unused files while preserving dynamically indexed asset sets;
  - drafting and structuring this README.
  - drafting a project_management folder.

  **In development use (lbordana) :** Cline was used in plan (no file edition) mode for two things :
  - Help increase reactivity.
  - Help define a better hitbox for entities.

  **In development use (`rshikder`):**
  - **GitHub Copilot in VS Code** helped with the PyInstaller packaging work,
    including the root-level `pacman.spec`, `package.py`, the Makefile target,
    and packaging documentation. The build and lint checks were run to validate
    the changes.
  - **Claude** was used to provide project guidelines and assist with code
    review and testing. Its suggestions were reviewed against the project and
    checked during development.

## Project Management

The detailed project-management evidence is stored in the dedicated [`project_management/`](project_management/) directory, one numbered file per item below.

- **Approach and tools:** git only — no external board or notes tool; the team agreed on an engine/display split (engine first, display added on top of it), with `guidelines_ui.md` as the contract and commit messages as the task log. See [`00_approach_and_tools.md`](project_management/00_approach_and_tools.md).
- **Team organization and decisions:** Raihan Shikder (`rshikder`) owns the engine, Lucas Bordanave (`lbordana`) the graphical display; boundary decisions were written in `guidelines_ui.md` and issues fixed in `fix:` commits. See [`01_team_organization_and_decisions.md`](project_management/01_team_organization_and_decisions.md).
- **Timeline and progress tracking:** about one month of work was planned and about two months (2026-10-22 → 2026-12-15) were needed because of rest periods; the engine-first order was followed. See [`02_timeline_and_progress.md`](project_management/02_timeline_and_progress.md).
- **Project analysis and choices:** Pygame + pyvidplayer2, engine/display separation through a `GameSession` facade, validated JSON config, a maze adapter over the assigned generator, JSON highscores. See [`03_project_analysis_and_choices.md`](project_management/03_project_analysis_and_choices.md).
- **Risks and mitigation:** generator, config, highscore and integration risks were mitigated; the schedule overrun occurred, and packaging on a public platform, the CLI config argument and automated tests are still open. See [`04_risks_and_mitigation.md`](project_management/04_risks_and_mitigation.md).
- **Acceptance tests and bug tracking:** manual acceptance list with pass/partial/not-done results and the bug table (2026-11-27 → 2026-12-15). See [`05_acceptance_tests_and_bug_tracking.md`](project_management/05_acceptance_tests_and_bug_tracking.md).
- **Blocking points and conflicts:** reactivity and hitbox blockers solved on 2026-12-04, the next-position bug of 2026-11-27, See [`06_blocking_points_and_conflicts.md`](project_management/06_blocking_points_and_conflicts.md).






