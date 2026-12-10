"""Launch the Pac-Man application."""

import sys

from src.app import main
from src.interface.visualizer import Window

if __name__ == "__main__":
    display = Window()
    display.launch()
    sys.exit(main(sys.argv))
