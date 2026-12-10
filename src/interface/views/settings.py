import pygame as pg

from typing import Generator

from src.interface.actions.buttons_actions import ButtonAction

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

    def _draw_frame(self) -> Generator:
        surface_w = self._surface.get_width()
        title_font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                                  self._scale.text(1.6))
        resolution = title_font.render("Resolution".ljust(25, '.'), True, "white")
        fullscreen = title_font.render("Fullscreen".ljust(25, '.'), True, "white")
        sound = title_font.render("Sound".ljust(25, '.'), True, "white")
        cinematics = title_font.render("Cinematics".ljust(25, '.'), True, "white")

        frame_size = self._scale.size(70, 60)
        frame_pos = (surface_w / 2 - frame_size[0] / 2,
                     self._scale.pos_height(25))
        frame = pg.Rect(frame_pos, frame_size)

        while self._running:
            pg.draw.rect(self._surface, "gray17", frame, border_radius=20)
            pg.draw.rect(self._surface, "goldenrod1", frame, 10, 20)

            self._surface.blit(resolution, self._scale.pos(20, 33))
            self._surface.blit(fullscreen, self._scale.pos(20, 46))
            self._surface.blit(sound, self._scale.pos(20, 60))
            self._surface.blit(cinematics, self._scale.pos(20, 73))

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
            ViewAction.COMMANDS,
            color="gray32")

        self._menu_button_exit = MenuButton(
            pos_exit,
            size_exit,
            "Return to menu",
            self._surface,
            ViewAction.MENU,
            color="gray32")

        arrow_left_res = MenuButton(
            self._scale.pos(61, 32),
            self._scale.size(3, 4),
            "<",
            self._surface,
            ButtonAction.MINUS_RES,
            self._scale.text(1.2))

        arrow_right_res = MenuButton(
            self._scale.pos(80, 32),
            self._scale.size(3, 4),
            ">",
            self._surface,
            ButtonAction.PLUS_RES,
            self._scale.text(1.2))

        arrow_left_fullscreen = MenuButton(
            self._scale.pos(61, 45),
            self._scale.size(3, 4),
            "<",
            self._surface,
            ButtonAction.SWITCH_FULLSCREEN,
            self._scale.text(1.2))

        arrow_right_fullscreen = MenuButton(
            self._scale.pos(80, 45),
            self._scale.size(3, 4),
            ">",
            self._surface,
            ButtonAction.SWITCH_FULLSCREEN,
            self._scale.text(1.2))

        arrow_left_sound = MenuButton(
            self._scale.pos(61, 59),
            self._scale.size(3, 4),
            "<",
            self._surface,
            ButtonAction.MINUS_SOUND,
            self._scale.text(1.2))

        arrow_right_sound = MenuButton(
            self._scale.pos(80, 59),
            self._scale.size(3, 4),
            ">",
            self._surface,
            ButtonAction.PLUS_SOUND,
            self._scale.text(1.2))

        arrow_left_cinematics = MenuButton(
            self._scale.pos(61, 72),
            self._scale.size(3, 4),
            "<",
            self._surface,
            ButtonAction.SWITCH_CINEMATICS,
            self._scale.text(1.2))

        arrow_right_cinematics = MenuButton(
            self._scale.pos(80, 72),
            self._scale.size(3, 4),
            ">",
            self._surface,
            ButtonAction.SWITCH_CINEMATICS,
            self._scale.text(1.2))

        while self._running:

            self._menu_button_commands.render()
            self._menu_button_exit.render()

            arrow_left_res.render()
            arrow_right_res.render()
            arrow_left_fullscreen.render()
            arrow_right_fullscreen.render()
            arrow_left_sound.render()
            arrow_right_sound.render()
            arrow_left_cinematics.render()
            arrow_right_cinematics.render()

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
        frame = self._draw_frame()
        title = self._draw_title()

        while self._running:
            self._surface.fill('lightcyan')

            next(title)
            next(frame)
            next(buttons)
            self._get_events()
            pg.display.flip()
