import pygame as pg

from typing import Generator

from .view_abstract_base import View, ASSETS_PATH
from .commands import Commands
from ..actions.views_actions import ViewAction
from ..buttons import MenuButton


class Settings(View):
    def __init__(self, surface: pg.Surface):
        super().__init__(surface)
        self._running = True

    def _draw_title(self) -> Generator:
        title_font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                                  self._scale.text(7))
        title_text = title_font.render("SETTINGS", True, "darkgoldenrod1")
        title_w = title_text.get_width()

        animation = "up"
        variant_h = self._scale.pos_height(8)
        time = pg.time.Clock()
        last_time = time.tick()
        current_time = last_time

        while self._running:

            current_time += time.tick(60)

            if animation == "down" and variant_h >= self._scale.pos_height(9):
                animation = "up"
            elif animation == "up" and variant_h <= self._scale.pos_height(7):
                animation = "down"

            if animation == "up" and current_time - 40 >= last_time:
                last_time = current_time
                variant_h -= self._scale.pos_height(0.1)
            elif animation == "down" and current_time - 40 >= last_time:
                last_time = current_time
                variant_h += self._scale.pos_height(0.1)

            title_pos = (self._surface.get_width() / 2 - title_w / 2,
                         variant_h)

            self._surface.blit(title_text, title_pos)

            yield

    def _update_buttons(self) -> Generator:
        width = self._surface.get_width()
        height = self._scale.pos_height(90)

        size_commands = self._scale.size(25, 5)
        size_exit = self._scale.size(40, 5)

        pos_center = (width / 2) - ((size_commands[0] + size_exit[0] + 60) / 2)
        pos_commands = (pos_center, height)
        pos_exit = (pos_center + 60 + size_commands[0], height)

        self._menu_button_commands = MenuButton(
            pos_commands,
            size_commands,
            "Commands",
            self._surface,
            ViewAction.COMMANDS)

        self._menu_button_exit = MenuButton(
            pos_exit,
            size_exit,
            "Return to menu",
            self._surface,
            ViewAction.MENU)

        while self._running:

            self._menu_button_commands.render()
            self._menu_button_exit.render()

            yield

    def _get_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT or event.type == ViewAction.EXIT.value:
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False
            if event.type == ViewAction.MENU.value:
                pg.event.post(pg.event.Event(ViewAction.MENU.value))
                self._running = False
            if event.type == ViewAction.COMMANDS.value:
                commands = Commands(self._surface, True)
                commands.run()

    def run(self):
        buttons = self._update_buttons()
        title = self._draw_title()

        while self._running:
            self._surface.fill('lightcyan')

            next(title)
            next(buttons)
            self._get_events()
            pg.display.flip()
