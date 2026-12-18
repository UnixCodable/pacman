import pygame as pg
from pyvidplayer2 import Video

from src.config import InterfaceSettings
from .views import Cinematics, Menu, Settings, Leaderboard, Game
from .actions.views_actions import ViewAction

pg.init()
pg.display.set_caption("Pacman: 44 years later")


class Window:
    """Own the application window and switch between views."""

    def __init__(self, config_path: str = "config.json") -> None:
        """Initialise the display, intro cinematic, and menu."""
        InterfaceSettings.load()
        self._config_path = config_path

        if InterfaceSettings().fullscreen:
            self._surface = pg.display.set_mode(
                InterfaceSettings().size, pg.FULLSCREEN)
        else:
            self._surface = pg.display.set_mode(InterfaceSettings().size)
        self._running = True
        self._intro = Cinematics(
            Video('src/interface/assets/cinematics/intro.mp4'),
            self._surface
        )
        self._menu = Menu(self._surface)

    def _get_events(self) -> None:
        """Dispatch global view actions to the matching views."""
        for event in pg.event.get():
            if event.type == ViewAction.SETTINGS.value:
                self._settings = Settings(self._surface)
                self._settings.run()
            if event.type == ViewAction.LEADERBOARD.value:
                self._leaderboard = Leaderboard(self._surface)
                self._leaderboard.run()
                self._menu = Menu(self._surface)
                self._menu.run()
            if event.type == ViewAction.GAME.value:
                self._game = Game(self._surface, self._config_path)
                self._game.run()
            if event.type == ViewAction.MENU.value:
                self._menu = Menu(self._surface)
                self._menu.run()
            if event.type == ViewAction.EXIT.value:
                self._running = False
                pg.quit()
                break

    def launch(self) -> None:
        """Play the intro and run the main application loop."""
        if InterfaceSettings().cinematics:
            self._intro.run()
        self._get_events()
        if self._running:
            self._menu.run()
        while self._running:
            self._get_events()
