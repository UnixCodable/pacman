# 03 — Project analysis and associated choices

## Objective

Recreate the arcade game **Pac-Man** in Python with an object-oriented,
modular architecture and a simple graphical library (subject: *Mandatory part*,
Chapter IV), while satisfying the constraints of the *Common Instructions*
(flake8, mypy, PEP 257 docstrings, graceful error handling).

Game loop required by the subject:
`Main Menu -> Play -> Win or Lose -> Enter name for highscore -> Back to Main Menu`.

## Scope

### Delivered

- Configuration through a JSON file with comment support and safe defaults.
- Maze generation via the assigned external **A-Maze-ing** package
  (`mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl`), used unmodified
  with `perfect=False`.
- Cell-based player movement with buffered turns, pacgums and super-pacgums,
  lives, level timer, scoring and multi-level progression.
- Four ghost behaviours (chaser, ambusher, unpredictable, wanderer), frightened
  mode and delayed respawning (`src/ghost.py`).
- Persistent top-10 highscores in JSON with name validation.
- Pygame display: intro cinematic, main menu, game view/HUD, pause menu, cheat
  mode, commands screen, settings, leaderboard, victory and game-over screens
  with name entry.
- Required `Makefile` targets: `install`, `run`, `debug`, `clean`, `lint`,
  `lint-strict`.
- README with every section required by Chapter IX.

### Not delivered / open

- **Packaging to a public platform** (Steam/Itch.io) and the packaging
  script/spec at the repository root (Chapter VII).
- **Automated test suite** (`pytest`/`unittest`): only manual acceptance tests
  were performed (see
  [05_acceptance_tests_and_bug_tracking.md](05_acceptance_tests_and_bug_tracking.md)).
- **CLI argument for the config file** (subject V.1): `pac-man.py` takes no
  argument today; `src/interface/views/game.py` loads `"config.json"` directly.

## Constraints taken from the subject

| Constraint | How the project handles it |
|---|---|
| Python ≥ 3.10 | `requires-python = ">=3.13"` in `pyproject.toml` |
| flake8 + mypy, type hints, PEP 257 docstrings | `make lint`, `make lint-strict`; docstrings added 2026-12-15 |
| No Python traceback on any config/file error | `ConfigError` + logging in `src/config.py`, tolerant `HighscoreTable.load()` |
| External maze generator used as-is | Adapter `MazeGeneration` in `src/maze_loader.py` |
| `PERFECT = False` | `perfect=False` passed to the generator (`src/maze_loader.py:62`) |
| JSON config with `#` comments | `ConfigParser` strips `#` and `//` whole-line comments before `json.loads` |
| Unknown keys ignored, invalid values clamped to safe defaults | `get_int` / `get_float` / `get_str` warn and fall back to the default |
| Graphics library MLX-equivalent | Pygame (display, events, surfaces, images, mixer, timing — each has an MLX equivalent) |

## Key technical choices

| Decision | Alternative considered | Reason / trade-off |
|---|---|---|
| **Pygame** for the display, **pyvidplayer2** for the intro video | MLX, raw `pygame` only, `arcade` | Pygame is a thin, MLX-equivalent wrapper with mature event/font/surface APIs; pyvidplayer2 was added only because Pygame cannot decode the intro video. Cost: one extra dependency. |
| **Engine / display separation** with a written contract (`guidelines_ui.md`) | One developer builds everything, or the display reads engine internals | Allowed two people to work in parallel without merge conflicts, and keeps the rules testable without a display. |
| **`GameSession` facade** (`src/session.py`) wrapping `Game` + `Maze` + `Cheats` | Display calls `Game` directly | One object to read per frame (`session.update(dt)`, `session.set_direction(...)`, `session.apply_cheat(...)`); the display cannot corrupt game state. |
| **Config parsed by a dedicated `ConfigParser`** with per-key range checks | `json.load` + ad-hoc `.get()` | Centralises clamping, defaults and warnings; produces clear messages instead of tracebacks. |
| **Maze adapter** (`MazeGeneration`) decoding bitmask cells (N/E/S/W = 1/2/4/8) into `set[Direction]` | Using the generator's maze objects directly | The external package is installed as a wheel and must not be modified; the adapter also validates dimensions and reachability and retries with other seeds when no fixed seed is given. |
| **Fixed seed for level 1, random afterwards** (`seed: 42`, then random seeds) | Seed every level | Follows the subject (first level reproducible, later levels random) and matches "level structure" VI.1. |
| **Highscores as a JSON list of `{name, score}`** with atomic save (`tempfile` + `os.replace`) | SQLite, CSV, plain text | Human-readable, no dependency, diffs are trivial; atomic replace prevents a half-written file if the game is closed while saving. |
| **Two settings files**: `config.json` (game rules) and `interface_settings.json` (resolution, fullscreen, sound, cinematics) | One file | The game config is the one peer reviewers edit; display preferences are per-machine and git-ignored. |
| **Cheat mode as an `Enum` + dataclass** (`src/cheats.py`) | Hard-coded key checks in the display | Keeps all switches in one place and sets `used = True`, which excludes a cheated run from the leaderboard. |
| **Readable, typed `dataclasses`** (`Config`, `LevelConfig`, `Cheats`, `HighscoreEntry`) | Plain dicts / tuples | `mypy` can check field access, and defaults live next to the types. |
| **Display-side smoothness moved into the engine** (`_exact_pos`, `HITBOX = 0.3`, immediate reversal on 2026-12-04) | Smoothing the sprites only in the display | Collisions and rendering then use the same continuous position, so what the player sees matches what the game checks (see [06_blocking_points_and_conflicts.md](06_blocking_points_and_conflicts.md)). |

## Trade-offs accepted

- **No automated tests** — saved time, but regressions had to be caught by
  hand; the cheat-mode shortcuts (skip level, invincible) were used to speed up
  manual passes.
- **Game feel took priority over schedule** — movement and rendering were
  iterated on between 27 November and 4 December, which cost roughly two
  weeks of the one-month target.
