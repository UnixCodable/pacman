"""Launch the Pac-Man application."""

import logging
import os
import sys
from pathlib import Path

import pygame as pg

from src.config import Config, ConfigError, ConfigParser

logger = logging.getLogger(__name__)


def main() -> None:
    """Start the game with a CLI or bundled configuration file."""
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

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

    try:
        config: Config = ConfigParser().load_config(config_path)
        from src.interface.visualizer import Window

        display = Window(config)
        display.launch()

    except (ConfigError, OSError, pg.error) as error:
        logger.error("%s", error)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
