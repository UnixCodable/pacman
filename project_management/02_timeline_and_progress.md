# 02 — Timeline and progress tracking

## Plan and actual duration

The team planned the whole project for **about one month of work**. Both
members also needed rest periods, so the elapsed time was **about two months**:
**2026-10-22** (repository initialised) → **2026-12-15** (last code commit: QA
and README). Total: 70 commits on `main` (78 across all branches).

## Phases

| Phase | Order agreed | Actual period |
|---|---|---|
| 1 — Engine (config, maze, maze loader, game/player, ghosts, cheats, session) | first | 2026-10-22 → 2026-11-08 (`ready for utilizing with ui`) |
| 2 — Graphical display added on the engine (window, assets, maze drawing, game view, menus, settings, leaderboard) | after the engine | 2026-10-27 (first assets) → 2026-12-14 (settings management) |
| 3 — QA and documentation (fixes, docstrings, mypy/flake8, README) | at the end | 2026-12-15 |
| 4 — This project-management folder | before submission | 2026-12-16 → 2026-12-18 |
| 5 — Packaging on a public platform (subject Ch. VII)

## Progress compared with the plan

The agreed order — engine first, display afterwards — was followed: the engine
was declared ready for the display on 2026-11-08, `guidelines_ui.md` was
updated on 2026-11-12 and the first maze was drawn in the window on
2026-11-13. The display then grew on top of the engine, and most of the extra
time went into it: the game view was reworked for smoothness and hitboxes until
2026-12-04, and the settings screen took 2026-12-09 → 2026-12-14. The one-month
target stretched to about two months because of the rest periods both members
took and this display iteration; QA was compressed into a single day
(2026-12-15) and the packaging requirement had not started when this folder was
written.

## Main steps in the history

The history reads as four big steps: the engine skeleton is written between
22 October and 1 November (config, maze, maze loader, game, player, ghosts,
cheats, session); the display branch is merged into `main` on 12 November once
the contract exists; from 13 November to 4 December the game view comes alive
(maze drawing, keyboard movement, ghosts and faces, levels, HUD, hitbox,
smoother rendering); finally, 7–15 December adds the final screen, leaderboard,
settings, commands, sound, then docstrings, mypy/flake8 and the README. After
the merge the largest changes are the commits that add a whole screen
(`feat: added better UI`, `feat: added final screen and wip on leaderboard`,
`feat: settings management`) and the two engine passes that changed how
movement and collisions work (27 November and 4 December).
