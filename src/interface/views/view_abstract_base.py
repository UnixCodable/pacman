import pygame as pg

from abc import ABC, abstractmethod

from ..tools.scales import Scaling

ASSETS_PATH = "src/interface/assets"


class View(ABC):

    def __init__(self, surface: pg.Surface) -> None:
        self._running = True
        self._surface = surface
        self._scale = Scaling(self._surface)

    @abstractmethod
    def _get_events(self) -> None:
        pass

    @abstractmethod
    def run(self) -> None:
        pass
