# 00 — Approach and tools

## Approach

The team agreed on a lightweight, git-based approach at the start:

- **One owner per part.** The project was cut along a single seam: **Raihan
  Shikder** (`rshikder`) owns the **game engine** (`src/config.py`, `src/maze.py`,
  `src/maze_loader.py`, `src/game.py`, `src/entities.py`, `src/ghost.py`,
  `src/cheats.py`, `src/highscores.py`, `src/session.py`) and **Lucas Bordanave**
  (`lbordana`) owns the **graphical display** (`src/interface/`), with
  `pac-man.py` as the entry point that opens the window.
- **Engine first, display afterwards.** The team agreed that the engine would be
  built first, and that the graphical display would then be added on top of it
  with Lucas making his own adjustments on the display side. The engine was
  declared ready for the display on 2026-11-08 and the first maze was drawn in
  the window on 2026-11-13.
- **A written guidelines file for display connection with engine.** `guidelines_ui.md` (written by Raihan,
  updated 2026-11-12) fixes the interface: the engine (`GameSession`) holds all
  the rules; the display reads it, forwards key presses and calls
  `session.update(dt)` once per frame; the display never moves a sprite,
  computes a score or checks a collision.

## Tools

- **Git only** — no Kanban board, no Gantt tool, no shared notes application.
  Branches (`rai`, `game_session`, `interface`, `visual_position`), one merge
  into `main` on 2026-11-12, and commit messages (`feat:`, `fix:`, `merge:`) used
  as the task log.
- **`guidelines_ui.md`** — the engine/display contract, and the file both
  members checked when work crossed the boundary.
- **`Makefile`** (written by Raihan, corrected by Lucas on 2026-12-12 and
  2026-12-15) as the single way to build and run: `install`, `run`, `debug`,
  `clean`, `lint`, `lint-strict`.
- **`flake8` + `mypy`** for the coding standards, run with `make lint` and
  `make lint-strict`.

## How progress was tracked

Progress was tracked through the branches and commit messages themselves:
there was no separate reporting document during the project. The files in this
directory are therefore written **retrospectively** (2026-12-16 → 2026-12-18)
from `git log`, the source code and the team's memory. They describe what was
actually decided and done, including what slipped and what is still open,
rather than a plan invented after the fact. See
[01_team_organization_and_decisions.md](01_team_organization_and_decisions.md)
for who did what and [02_timeline_and_progress.md](02_timeline_and_progress.md)
for the phases.
