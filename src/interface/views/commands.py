import pygame as pg

from typing import Generator

from .view_abstract_base import View
from ..actions.views_actions import ViewAction
from ..buttons import MenuButton


class Commands(View):
    def __init__(self, surface: pg.Surface, updatable: bool):
        super().__init__(surface)
        self._running = True
        self._updatable = updatable

    def _update_buttons(self) -> Generator:
        width = self._surface.get_width()
        height = self._scale.pos_height(70)

        size_exit = self._scale.size(40, 5)

        pos_center = (width / 2) - (size_exit[0] / 2)
        pos_exit = (pos_center, height)

        button_exit = MenuButton(
            pos_exit,
            size_exit,
            "Return",
            self._surface,
            ViewAction.EXIT)

        while self._running:

            button_exit.render()

            yield

    def _get_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False
            if event.type == ViewAction.EXIT.value:
                self._running = False

    def run(self):

        while self._running:
            self._surface.fill('lightcyan')
            self._get_events()
            pg.display.flip()
