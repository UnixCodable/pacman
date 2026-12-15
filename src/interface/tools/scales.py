import pygame as pg


class Scaling:
    """Convert percentages of a surface into pixel sizes and positions."""

    def __init__(self, surface: pg.Surface):
        """Store the surface used for scaling calculations."""
        self._surface = surface

    def size(self, x: float, y: float) -> tuple[int, int]:
        """Return the pixel size for the given percentages."""
        width = self._surface.get_width()
        height = self._surface.get_height()
        x /= 100
        y /= 100
        return (int(width * x), int(height * y))

    def pos(self, x: float, y: float) -> tuple[int, int]:
        """Return the pixel position for the given percentages."""
        width = self._surface.get_width()
        height = self._surface.get_height()
        x /= 100
        y /= 100
        return (int(width * x), int(height * y))

    def pos_height(self, y: float) -> int:
        """Return the pixel height for the given percentage."""
        height = self._surface.get_height()
        y /= 100
        return int(height * y)

    def pos_width(self, y: float) -> int:
        """Return the pixel width for the given percentage."""
        width = self._surface.get_width()
        y /= 100
        return int(width * y)

    def text(self, scale: float) -> int:
        """Return the font size for the given percentage of surface height."""
        width = self._surface.get_height()
        scale /= 100
        return int(width * scale)

    def maze(self, maze: pg.Surface) -> float:
        """Return the scale factor that fits the maze inside the surface."""
        screen_height = self._surface.get_height()

        maze_initial_height = maze.get_height()
        maze_initial_width = maze.get_width()

        height_ratio = screen_height / maze_initial_height
        width_ratio = screen_height / maze_initial_width

        return min([height_ratio, width_ratio])
