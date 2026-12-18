"""Launch the Pac-Man application."""

import os
import sys
from pathlib import Path

from src.interface.visualizer import Window


def main() -> None:
    """Start the game with a CLI or bundled configuration file."""
    is_frozen = getattr(sys, "frozen", False)
    if is_frozen:
        os.chdir(Path(sys.executable).resolve().parent)
        if len(sys.argv) > 2:
            raise SystemExit("Usage: Pacman [config.json]")
        config_path = sys.argv[1] if len(sys.argv) == 2 else "config.json"
    else:
        if len(sys.argv) != 2:
            raise SystemExit("Usage: python3 pac-man.py config.json")
        config_path = sys.argv[1]

    display = Window(config_path)
    display.launch()


if __name__ == "__main__":
    main()
