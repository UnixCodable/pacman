import pygame as pg

from abc import ABC, abstractmethod

from ..tools.scales import Scaling

ASSETS_PATH = "src/interface/assets"


class View(ABC):
    """Base class for screens rendered on a pygame surface."""

    def __init__(self, surface: pg.Surface) -> None:
        """Initialise the view with its target surface and scaler."""
        self._running = True
        self._surface = surface
        self._scale = Scaling(self._surface)

    @abstractmethod
    def _get_events(self) -> None:
        """Process the view's pygame events."""
        pass

    @abstractmethod
    def run(self) -> None:
        """Run the view's rendering loop."""
        pass
