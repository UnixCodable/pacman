# 01 — Team organization and decisions

## Members and files

Work was split along the engine/display boundary so both members could make
progress without touching the same files.

| Member (login) | Files |
|---|---|
| **Raihan Shikder** (`rshikder`) | **Engine:** `src/config.py`, `src/maze.py`, `src/maze_loader.py`, `src/game.py`, `src/entities.py`, `src/ghost.py`, `src/cheats.py`, `src/highscores.py`, `src/session.py`, `src/__init__.py`<br>**Project files:** `config.json`, `.gitignore`, the `mazegenerator` wheel, the initial `pyproject.toml`, **`guidelines_ui.md`** (engine/display contract) and the **`Makefile`** |
| **Lucas Bordanave** (`lbordana`) | **Graphical display:** `src/interface/visualizer.py`, `src/interface/buttons.py`, `src/interface/tools/scales.py`, `src/interface/actions/buttons_actions.py`, `src/interface/actions/views_actions.py`, `src/interface/views/__init__.py`, `src/interface/views/view_abstract_base.py`, `src/interface/views/cinematics.py`, `src/interface/views/commands.py`, `src/interface/views/final.py`, `src/interface/views/game.py`, `src/interface/views/leaderboard.py`, `src/interface/views/menu.py`, `src/interface/views/settings.py`, and every asset under `src/interface/assets/` (maze tiles, Pac-Man frames, ghost faces, sounds)<br>**Project files:** `pac-man.py` (wired to the window), `README.md`, the mypy settings in `pyproject.toml`, and the corrections to the `Makefile` (`uv run`, mypy flags) |

Raihan wrote `guidelines_ui.md` and the first `Makefile`; Lucas corrected the
`Makefile` later (`uv run`, mypy flags). Lucas also made small fixes in engine
files (`src/game.py`, `src/ghost.py`, `src/maze.py`, `src/config.py`,
`src/session.py`, `src/maze_loader.py`) while integrating the display.

## How work was organised

- **Branches:** `main` plus feature branches `rai` (engine), `game_session`
  (session facade), `interface` and `visual_position` (display); integrated with
  one merge into `main` on 2026-11-12.
- **Order of work:** the engine came first, then the display was added on top of
  it (see [00_approach_and_tools.md](00_approach_and_tools.md)).
- **Interface contract:** the engine was declared ready for the display on
  2026-11-08 and Raihan wrote `guidelines_ui.md` on 2026-11-12. It states the rule
  the team followed: *the engine (`GameSession`) holds all the rules; the display
  reads it, forwards key presses and calls `session.update(dt)` once per frame;
  the display never moves, scores or checks collisions.*
- **Commit messages as the logbook:** every change was committed with a short
  `feat:`/`fix:` message naming the screen or subsystem, so the history itself is
  the progress record (see [02_timeline_and_progress.md](02_timeline_and_progress.md)).

## How decisions were made

| Decision | Made by | How |
|---|---|---|
| Pygame + pyvidplayer2 as the graphics/audio stack | Lucas | Chosen when the first assets were integrated (2026-10-27); engine stayed display-independent |
| Engine/display split and `GameSession` facade | Raihan, with Lucas consuming it | Written in `guidelines_ui.md`; enforced by imports (`src/interface/views/game.py` only builds a `ConfigParser` and a `GameSession`) |
| Config defaults and clamping ranges | Raihan | Encoded in `src/config.py` (`MIN_SIZE = 5`, `MAX_SIZE = 50`, `MAX_LEVELS = 10`, …) and documented in the README |
| Highscore format and atomic save | Raihan | `HighscoreTable` with `tempfile.NamedTemporaryFile` + `os.replace` |
| Display preferences kept in `interface_settings.json` | Lucas | Implemented in `InterfaceSettings` (`src/config.py`) and wired to the settings view on 2026-12-14 |

Day-to-day decisions were taken by whoever owned the area; anything crossing
the boundary was checked against `guidelines_ui.md` or asked through WhatsApp.

## How issues were handled

Issues were handled in place: a `fix:` commit as soon as the bug was understood —
the hitbox and next-position corrections at the end of November, the game loop
that could crash depending on event order on 30 November, `make run` going
through `uv run` on 12 December, and on 15 December collisions with frozen
ghosts, a duplicate menu after the final screen, and leaving during the intro
cinematic. The bug list is in
[05_acceptance_tests_and_bug_tracking.md](05_acceptance_tests_and_bug_tracking.md);
the blocking points are in
[06_blocking_points_and_conflicts.md](06_blocking_points_and_conflicts.md).
