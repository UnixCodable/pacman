import pygame as pg

from src.config import InterfaceSettings
from typing import Generator
from time import time

from .view_abstract_base import View, ASSETS_PATH
from ..actions.views_actions import ViewAction
from ..buttons import MenuButton


class Menu(View):
    """Display the main menu and its navigation buttons."""

    def __init__(self, surface: pg.Surface):
        """Create the menu view, footer, and menu music."""

        super().__init__(surface)

        self._footer = pg.image.load('src/interface/assets/footer.png')
        self._sound = pg.mixer.Sound("src/interface/assets/sounds/menu.mp3")
        self._sound.set_volume(InterfaceSettings().sound / 10)

    def _animated_background(self) -> Generator[None, None, None]:
        """Draw the scrolling background and central frame."""

        frame_size = self._scale.size(40, 70)
        frame_pos = (self._surface.get_width() / 2 - frame_size[0] / 2,
                     self._surface.get_height() / 2 - frame_size[1] / 2)
        frame = pg.Rect(frame_pos, frame_size)

        background = pg.image.load(f"{ASSETS_PATH}/background.png")
        background = pg.transform.scale(background, self._surface.get_size())

        pos_w_image_1 = 0
        pos_w_image_2 = 0 + self._surface.get_width()

        last_time = time()
        current_time = time()

        while self._running:

            current_time = time()

            if current_time - 0.007 >= last_time:
                last_time = current_time
                pos_w_image_1 -= 1
                pos_w_image_2 -= 1

            self._surface.blit(background, (pos_w_image_1, 0))
            self._surface.blit(background, (pos_w_image_2, 0))
            pg.draw.rect(self._surface, "gray17", frame, border_radius=20)
            pg.draw.rect(self._surface, "goldenrod1", frame, 10, 20)

            if pos_w_image_1 == -self._surface.get_width():
                pos_w_image_1 = 0
                pos_w_image_2 = 0 + self._surface.get_width()

            yield

    def _get_events(self) -> None:
        """Handle menu navigation and quit events."""
        for event in pg.event.get(exclude=(pg.KEYUP, pg.MOUSEBUTTONUP)):
            if event.type == pg.QUIT:
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False
            if event.type == ViewAction.GAME.value:
                pg.event.post(pg.event.Event(ViewAction.GAME.value))
                self._running = False
            if event.type == ViewAction.SETTINGS.value:
                pg.event.post(pg.event.Event(ViewAction.SETTINGS.value))
                self._running = False
            if event.type == ViewAction.LEADERBOARD.value:
                pg.event.post(pg.event.Event(ViewAction.LEADERBOARD.value))
                self._running = False
            if event.type == ViewAction.EXIT.value:
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False

    def _update_buttons(self) -> None:
        """Create the main menu buttons."""
        width = self._surface.get_width()
        height = self._surface.get_height() * 0.75

        size_play = self._scale.size(15, 5)
        size_leaderboard = self._scale.size(33, 5)
        size_settings = self._scale.size(25, 5)
        size_exit = self._scale.size(15, 5)

        pos_play = ((width / 2) - (size_play[0] / 2), height / 4)
        pos_leaderboard = ((width / 2) - (size_leaderboard[0] / 2),
                           height / 4 * 2)
        pos_settings = ((width / 2) - (size_settings[0] / 2), height / 4 * 3)
        pos_exit = ((width / 2) - (size_exit[0] / 2), height / 4 * 4)

        self._menu_button_play = MenuButton(
            pos_play,
            size_play,
            "Play",
            self._surface,
            ViewAction.GAME)

        self._menu_button_leaderboard = MenuButton(
            pos_leaderboard,
            size_leaderboard,
            "Leaderboard",
            self._surface,
            ViewAction.LEADERBOARD)

        self._menu_button_settings = MenuButton(
            pos_settings,
            size_settings,
            "Settings",
            self._surface,
            ViewAction.SETTINGS)

        self._menu_button_exit = MenuButton(
            pos_exit,
            size_exit,
            "Exit",
            self._surface,
            ViewAction.EXIT)

    def run(self) -> None:
        """Run the main menu loop until an action is chosen."""

        pg.mixer.Channel(2).play(self._sound, loops=10000)
        background = self._animated_background()
        self._update_buttons()

        while self._running:
            next(background)
            self._menu_button_play.render()
            self._menu_button_leaderboard.render()
            self._menu_button_settings.render()
            self._menu_button_exit.render()
            self._get_events()
            pg.display.update()
