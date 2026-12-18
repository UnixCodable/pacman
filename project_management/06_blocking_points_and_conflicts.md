# 06 — Blocking points and conflicts

The blocking points below are technical; neither member reported an
interpersonal conflict (see the last section). They are listed as they were
hit, with the fix that unblocked them.

## Shared blocking points

| Date | Blocking point | Resolution |
|---|---|---|
| 2026-11-08 → 2026-11-13 | The display could not start until the engine exposed a stable way to drive the game | Contract written in `guidelines_ui.md` (engine declared ready 2026-11-12); `GameSession` used as the single entry point; first maze drawn 2026-11-13 |
| 2026-11-27 | **Position assigned before the move:** the player's position was updated first and the move validated afterwards, so the buffered turn and the hitbox test were applied to the wrong cell | Decide the next position first, then apply the move; the pending direction is read from the new cell (`src/entities.py`, `src/game.py`) |
| 2026-12-14 → 2026-12-15 | Lint and type debt accumulated during the fast display iteration | One final pass on 2026-12-15: docstrings, mypy settings in `pyproject.toml`, `Makefile` corrections (`uv run`, mypy flags), `feat: passing mypy + flake8` |
| 2026-12-15 → 2026-12-18 | **Still open:** packaging on a public platform (Ch. VII), config argument on the command line, automated tests | Not resolved; listed in [04_risks_and_mitigation.md](04_risks_and_mitigation.md) and [05_acceptance_tests_and_bug_tracking.md](05_acceptance_tests_and_bug_tracking.md) |

## Blocking points on the display side (Lucas Bordanave)

**Reactivity.** A change of direction only took effect when the sprite reached
the next cell centre, so the game felt unresponsive: pressing the opposite
arrow did nothing until the current cell was finished. The display was changed
to draw the sprite from the position it is heading to — the requested
direction applied immediately — instead of waiting for the factual position at
the next cell. In the 2026-12-04 engine pass this became: when the buffered
`desired` direction is the opposite of the current one, the direction is
switched at once and the movement timer is mirrored
(`accumulator = interval − accumulator`), so the sprite and the render react on
the same frame.

**Hitboxes.** Collisions were tested on the rounded cell position
(`ghost.position != player.position`, i.e. only when both sprites sat on the
same cell), while the sprites are drawn between cells. Two sprites could
therefore overlap on screen, or cross each other in a corridor, without a hit.
The same 2026-12-04 pass computes the real continuous position of each sprite
from its cell, its direction and its accumulator (`_exact_pos()` in
`src/game.py`) and compares the two sprites on both axes with a **30 % of a
cell** margin (`HITBOX = 0.3`, ±0.3 cell): the hit is registered as soon as
both |Δx| < 0.3 and |Δy| < 0.3 cells, which happens before the player reaches
the middle of the ghost's cell.

## Blocking points on the engine side (Raihan Shikder, `rshikder`)

The main engine-side blocker was a movement and collision issue found on
2026-11-27. The player's position was updated before the next move was
validated, so buffered turns and collision checks could use the wrong cell.
The engine was changed to decide and validate the next position before
applying the move.

On 2026-12-04, the engine and display work was coordinated to address delayed
reversals and missed collisions while sprites were between cells. The engine
used continuous positions for collision checks and a 0.3-cell hitbox, and
valid direction reversals were applied immediately. These fixes are also
recorded in the bug-tracking table in
[05_acceptance_tests_and_bug_tracking.md](05_acceptance_tests_and_bug_tracking.md).

## Conflicts

No interpersonal conflict occurred. Whenever the two sides disagreed on a
detail at the engine/display boundary, the rule in `guidelines_ui.md` decided
which side owned the code and the change was tried there.
