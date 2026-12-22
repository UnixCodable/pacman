"""Regression and crash-resistance tests for the Pac-Man project."""

import json
import os
import subprocess
import sys
from pathlib import Path
from random import Random
from typing import Any

import pytest

from src.cheats import Cheat, Cheats
from src.config import (
    Config,
    ConfigError,
    ConfigParser,
    InterfaceSettings,
    LevelConfig,
)
from src.entities import Player
from src.game import Game, GameState
from src.highscores import HighscoreTable, sanitize_name
from src.maze import Direction, Maze, MazeError
from src.maze_loader import MazeGeneration, MazeGenerationError
from src.session import GameSession


def open_maze(width: int = 5, height: int = 5) -> Maze:
    """Build a connected maze with open interior corridors."""
    walls: list[list[set[Direction]]] = []
    for y in range(height):
        row: list[set[Direction]] = []
        for x in range(width):
            blocked: set[Direction] = set()
            if y == 0:
                blocked.add(Direction.NORTH)
            if x == width - 1:
                blocked.add(Direction.EAST)
            if y == height - 1:
                blocked.add(Direction.SOUTH)
            if x == 0:
                blocked.add(Direction.WEST)
            row.append(blocked)
        walls.append(row)
    return Maze(width, height, walls)


def make_config(level_count: int = 1) -> Config:
    """Create a small deterministic configuration for logic tests."""
    return Config(
        highscore_filename="highscores.json",
        levels=[
            LevelConfig(5, 5, 1.0, 90, 1)
            for _ in range(level_count)
        ],
        lives=3,
        points_per_pacgum=10,
        points_per_super_pacgum=50,
        points_per_ghost=200,
        seed=42,
    )


def make_game(
    maze: Maze | None = None,
    cheats: Cheats | None = None,
) -> Game:
    """Create a game instance with one ghost and short deterministic rules."""
    return Game(
        maze or open_maze(),
        ghost_count=1,
        cheats=cheats,
        rng=Random(42),
    )


def test_config_accepts_comments_defaults_and_unknown_keys(
    tmp_path: Path,
) -> None:
    """Comments, unknown keys, and missing levels should use safe defaults."""
    path = tmp_path / "config.json"
    path.write_text(
        '# first comment\n'
        '{\n'
        '  // ignored comment\n'
        '  "unknown_setting": true\n'
        '}\n',
        encoding="utf-8",
    )

    config = ConfigParser().load_config(str(path))

    assert config.seed == 42
    assert config.lives == 3
    assert len(config.levels) == 10
    assert config.levels[0].width == 15


def test_config_invalid_values_use_defaults_and_log_warning(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Invalid values should not abort loading or accept booleans as integers."""
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps({
            "lives": True,
            "levels": [{"width": 4, "ghost_speed": "fast"}],
        }),
        encoding="utf-8",
    )

    config = ConfigParser().load_config(str(path))

    assert config.lives == 3
    assert config.levels[0].width == 15
    assert config.levels[0].ghost_speed == 1.0
    assert "using default" in caplog.text


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("{invalid", "invalid JSON"),
        ("[]", "top level must be a JSON object"),
    ],
)
def test_config_rejects_malformed_documents_cleanly(
    tmp_path: Path,
    content: str,
    message: str,
) -> None:
    """Malformed configuration should raise a clear domain exception."""
    path = tmp_path / "config.json"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(ConfigError, match=message):
        ConfigParser().load_config(str(path))


def test_config_missing_file_raises_clear_error(tmp_path: Path) -> None:
    """A missing configuration file should not leak a raw file exception."""
    with pytest.raises(ConfigError, match="file not found"):
        ConfigParser().load_config(str(tmp_path / "missing.json"))


def test_config_accepts_more_than_ten_levels(tmp_path: Path) -> None:
    """The minimum level requirement should not impose a maximum."""
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps({"levels": [{} for _ in range(11)]}),
        encoding="utf-8",
    )

    config = ConfigParser().load_config(str(path))

    assert len(config.levels) == 11


def test_parser_pads_levels_before_game_session(tmp_path: Path) -> None:
    """The parser supplies defaults and the session accepts that config."""
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps({"levels": [{"width": 7, "height": 7}]}),
        encoding="utf-8",
    )
    config = ConfigParser().load_config(str(path))

    session = GameSession(
        config,
        maze_factory=lambda width, height, seed, rng: open_maze(
            width, height
        ),
    )

    assert len(config.levels) == 10
    assert session.total_levels == 10


def test_interface_settings_recover_from_corrupt_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Malformed UI settings should be replaced with usable defaults."""
    monkeypatch.chdir(tmp_path)
    Path("interface_settings.json").write_text("{broken", encoding="utf-8")

    InterfaceSettings.load()

    assert InterfaceSettings().size == (1440, 1080)
    assert InterfaceSettings().sound == 10
    assert json.loads(Path("interface_settings.json").read_text())[
        "fullscreen"
    ] is False


def test_maze_rejects_inconsistent_walls() -> None:
    """Neighbouring cells cannot disagree about the shared wall."""
    walls = [
        [set(), {Direction.WEST}],
        [set(), set()],
    ]

    with pytest.raises(MazeError, match="inconsistent wall"):
        Maze(2, 2, walls)


@pytest.mark.parametrize(
    ("raw", "width", "height"),
    [
        ([[0]], 2, 1),
        ([[16]], 1, 1),
        ([[True]], 1, 1),
    ],
)
def test_maze_decoder_rejects_malformed_generator_output(
    raw: Any,
    width: int,
    height: int,
) -> None:
    """Invalid generator output should be normalized to MazeGenerationError."""
    with pytest.raises(MazeGenerationError):
        MazeGeneration.decode_cells(raw, width, height)


def test_external_maze_generator_produces_connected_reproducible_maze() -> None:
    """The assigned generator adapter should produce a valid seeded maze."""
    generator = MazeGeneration()
    first = generator.generate_maze(7, 7, 42, Random(1))
    second = generator.generate_maze(7, 7, 42, Random(2))

    assert first.is_connected()
    assert first.walls == second.walls


def test_player_moves_in_corridors_and_stops_at_walls() -> None:
    """Player movement must respect cell boundaries and blocked exits."""
    maze = open_maze()
    player = Player((3, 2))
    player.direction = Direction.EAST

    assert player.step(maze) is True
    assert player.position == (4, 2)
    assert player.step(maze) is False
    assert player.direction is None


def test_collecting_pacgums_and_power_pellets_updates_score() -> None:
    """Collectibles award configured points and activate frightened mode."""
    game = make_game()
    gum = next(iter(game.pacgums))
    game._eat(gum)

    assert game.score == 10
    assert gum not in game.pacgums

    power_pellet = next(iter(game.super_pacgums))
    game._eat(power_pellet)

    assert game.score == 60
    assert power_pellet not in game.super_pacgums
    assert game.ghosts_edible
    assert game.ghosts[0].frightened


def test_ghost_collision_costs_life_and_respawns_player() -> None:
    """A non-edible ghost collision consumes one life and resets positions."""
    game = make_game()
    game.ghosts[0].x, game.ghosts[0].y = game.player.position

    game._check_collisions()

    assert game.lives == 2
    assert game.player.position == game.player.start
    assert game.state is GameState.PLAYING


def test_invincibility_and_edible_ghost_collision() -> None:
    """Cheat invincibility prevents damage; edible ghosts award points."""
    cheats = Cheats(enabled=True, invincible=True)
    game = make_game(cheats=cheats)
    ghost = game.ghosts[0]
    ghost.x, ghost.y = game.player.position

    game._check_collisions()
    assert game.lives == 3

    game.activate_power()
    ghost.x, ghost.y = game.player.position
    game._check_collisions()

    assert game.score == 200
    assert ghost.is_respawning


def test_pause_freezes_game_timer() -> None:
    """Pausing must prevent timer and game-state updates."""
    game = make_game()
    game.toggle_pause()
    before = game.time_left

    game.update(1.0)

    assert game.state is GameState.PAUSED
    assert game.time_left == before


def test_timer_expiry_loses_life_without_crashing() -> None:
    """A level timeout should safely reduce lives and reset the timer."""
    game = make_game()
    game.time_left = 0.01

    game.update(0.1)

    assert game.lives == 2
    assert game.time_left == pytest.approx(game.level_max_time - 0.05)
    assert game.state is GameState.PLAYING


def test_session_progression_preserves_score_and_lives() -> None:
    """Winning one level should start the next while preserving run state."""
    session = GameSession(
        make_config(level_count=10),
        maze_factory=lambda width, height, seed, rng: open_maze(width, height),
        rng=Random(42),
    )
    session.game.score = 125
    session.game.lives = 2
    session.game.force_win()

    session.update(0.0)

    assert session.level_number == 2
    assert session.score == 125
    assert session.lives == 2
    assert session.state is GameState.PLAYING

    for _ in range(session.total_levels - 2):
        session.game.force_win()
        session.update(0.0)

    session.game.force_win()
    session.update(0.0)

    assert session.state is GameState.VICTORY


def test_session_handles_next_level_generation_failure() -> None:
    """A failed later maze generation should end cleanly with an error."""
    calls = 0

    def maze_factory(
        width: int,
        height: int,
        seed: int | None,
        rng: Random,
    ) -> Maze:
        nonlocal calls
        calls += 1
        if calls == 2:
            raise MazeGenerationError("generator unavailable")
        return open_maze(width, height)

    session = GameSession(make_config(10), maze_factory=maze_factory)
    session.game.force_win()

    session.update(0.0)

    assert session.state is GameState.GAME_OVER
    assert session.error == "generator unavailable"


def test_cheats_are_gated_and_level_skip_advances_session() -> None:
    """Cheats should be disabled by default and skip only when enabled."""
    session = GameSession(
        make_config(10),
        maze_factory=lambda width, height, seed, rng: open_maze(width, height),
    )

    assert session.apply_cheat(Cheat.EXTRA_LIFE) == "Cheat mode is off"
    assert session.toggle_cheat_mode() is True
    assert session.apply_cheat(Cheat.SKIP_LEVEL) == "Level skipped"
    session.update(0.0)

    assert session.level_number == 2
    assert session.cheats.used


def test_highscore_names_scores_order_and_persistence(tmp_path: Path) -> None:
    """Highscores should validate, rank, cap, save, and reload correctly."""
    path = tmp_path / "nested" / "highscores.json"
    table = HighscoreTable(path)

    assert table.add("A! very long name", 10) == 0
    assert table.add("Second", 50) == 0
    assert table.add("Negative", -1) == -1
    for score in range(20):
        table.add(f"P{score}", score + 100)

    assert len(table.entries) == 10
    assert table.entries[0].score == 119
    assert all(len(entry.name) <= 10 for entry in table.entries)
    assert table.save()

    reloaded = HighscoreTable(path)
    assert [entry.score for entry in reloaded.entries] == [
        entry.score for entry in table.entries
    ]


def test_highscore_load_recovers_from_corrupt_data(
    tmp_path: Path,
) -> None:
    """A corrupt highscore file should yield an empty table, not a crash."""
    path = tmp_path / "highscores.json"
    path.write_text("{bad json", encoding="utf-8")

    table = HighscoreTable(path)

    assert table.entries == []


def test_highscore_save_reports_filesystem_errors(tmp_path: Path) -> None:
    """An unwritable destination should return failure without raising."""
    parent_file = tmp_path / "not-a-directory"
    parent_file.write_text("file", encoding="utf-8")
    table = HighscoreTable(parent_file / "highscores.json")

    assert table.save() is False


def test_name_sanitization_uses_subject_constraints() -> None:
    """Names allow only alphanumerics and spaces, up to ten characters."""
    assert sanitize_name("Pac-Man!!! 42") == "PacMan 42"
    assert sanitize_name("   ") == "Player"
    assert len(sanitize_name("0123456789ABC")) == 10


@pytest.mark.parametrize("arguments", [[], ["one.json", "two.json"]])
def test_cli_argument_errors_show_usage_without_traceback(
    arguments: list[str],
) -> None:
    """Bad CLI argument counts should report usage without a Python traceback."""
    root = Path(__file__).resolve().parents[1]
    environment = os.environ.copy()
    environment["SDL_VIDEODRIVER"] = "dummy"
    environment["SDL_AUDIODRIVER"] = "dummy"

    result = subprocess.run(
        [sys.executable, str(root / "pac-man.py"), *arguments],
        cwd=root,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=15,
    )

    output = result.stdout + result.stderr
    assert result.returncode != 0
    assert "Usage: python3 pac-man.py config.json" in output
    assert "Traceback" not in output


def test_cli_config_errors_exit_cleanly_without_traceback(
    tmp_path: Path,
) -> None:
    """A missing config should fail at launch with a clear nonzero exit."""
    root = Path(__file__).resolve().parents[1]
    missing_config = tmp_path / "missing.json"
    environment = os.environ.copy()
    environment["SDL_VIDEODRIVER"] = "dummy"
    environment["SDL_AUDIODRIVER"] = "dummy"

    result = subprocess.run(
        [sys.executable, str(root / "pac-man.py"), str(missing_config)],
        cwd=root,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=15,
    )

    output = result.stdout + result.stderr
    assert result.returncode == 1
    assert "ERROR: file not found" in output
    assert "Traceback" not in output
