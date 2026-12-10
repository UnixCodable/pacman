import pygame as pg
import sys
from pyvidplayer2 import Video

from src.config import InterfaceSettings
from .views import Cinematics, Menu, Settings, Leaderboard, Game
from .actions.views_actions import ViewAction

pg.init()
pg.display.set_caption("Pacman: 44 years later")


class Window:
    def __init__(self):
        InterfaceSettings.load()

        if InterfaceSettings().fullscreen:
            self._surface = pg.display.set_mode(InterfaceSettings().size, pg.FULLSCREEN)
        else:
            self._surface = pg.display.set_mode(InterfaceSettings().size)
        self._running = True
        self._intro = Cinematics(
            Video('src/interface/assets/cinematics/intro.mp4'),
            self._surface
        )
        self._menu = Menu(self._surface)

    def _get_events(self):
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
                self._game = Game(self._surface)
                self._game.run()
            if event.type == ViewAction.MENU.value:
                self._menu = Menu(self._surface)
                self._menu.run()
            if event.type == ViewAction.EXIT.value:
                self._running = False
                pg.quit()
                sys.exit(0)
                break

    def launch(self) -> None:
        self._intro.run()
        self._get_events()
        self._menu.run()
        while self._running:
            self._get_events()
        pg.quit()
        sys.exit(0)


# if __name__ == "__main__":
#     display = Window()
#     display.launch()
