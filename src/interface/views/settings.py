import pygame as pg

from typing import Generator
from collections import deque

from src.config import InterfaceSettings
from src.interface.actions.buttons_actions import ButtonAction

from .view_abstract_base import View, ASSETS_PATH
from .commands import Commands
from ..actions.views_actions import ViewAction
from ..buttons import MenuButton


class Settings(View):
    """Display and modify the interface settings."""

    def __init__(self, surface: pg.Surface):
        """Create the settings view from current interface settings."""
        super().__init__(surface)
        self._running = True
        self._size_param = InterfaceSettings().size
        self._fullscreen_param = InterfaceSettings().fullscreen
        self._sound_param = InterfaceSettings().sound
        self._cinematics_param = InterfaceSettings().cinematics
        self._available_res = deque([mode for mode in pg.display.list_modes()
                                    if int(mode[1] * (4/3)) == mode[0]])

    def _draw_settings(self) -> Generator[None, None, None]:
        """Draw the current setting values."""
        font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                            self._scale.text(2.1))

        while self._running:

            res = str(self._size_param[0]) + 'x' + str(self._size_param[1])
            res_text = font.render(res, True, "white")
            fullscreen_text = font.render(
                "Yes" if self._fullscreen_param else "No", True, "white")
            cinematics_text = font.render(
                "Yes" if self._cinematics_param else "No", True, "white")
            sound_text = font.render(str(self._sound_param), True, "white")

            self._surface.blit(res_text, self._scale.pos(65, 33))
            self._surface.blit(fullscreen_text, self._scale.pos(70, 45))
            self._surface.blit(sound_text, self._scale.pos(70, 57))
            self._surface.blit(cinematics_text, self._scale.pos(70, 69))

            yield

    def _draw_title(self) -> Generator[None, None, None]:
        """Draw the animated settings title."""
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

    def _update_sound(self, volume_adjustment: int) -> None:
        """Adjust the sound level within its valid range."""

        if 0 <= self._sound_param + volume_adjustment <= 10:
            self._sound_param += volume_adjustment

    def _update_res(self, rotation: int) -> None:
        """Cycle through the available resolutions."""

        self._available_res.rotate(rotation)
        self._size_param = self._available_res[0]

    def _draw_frame(self) -> Generator[None, None, None]:
        """Draw the settings panel frame and labels."""
        surface_w = self._surface.get_width()
        title_font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                                  self._scale.text(2.2))
        resolution = title_font.render(
            "Resolution".ljust(25, '.'), True, "white")
        fullscreen = title_font.render(
            "Fullscreen".ljust(25, '.'), True, "white")
        sound = title_font.render(
            "Sound".ljust(25, '.'), True, "white")
        cinematics = title_font.render(
            "Cinematics".ljust(25, '.'), True, "white")

        frame_size = self._scale.size(70, 60)
        frame_pos = (surface_w / 2 - frame_size[0] / 2,
                     self._scale.pos_height(25))
        frame = pg.Rect(frame_pos, frame_size)

        while self._running:
            pg.draw.rect(self._surface, "gray17", frame, border_radius=20)
            pg.draw.rect(self._surface, "goldenrod1", frame, 10, 20)

            self._surface.blit(resolution, self._scale.pos(20, 33))
            self._surface.blit(fullscreen, self._scale.pos(20, 45))
            self._surface.blit(sound, self._scale.pos(20, 57))
            self._surface.blit(cinematics, self._scale.pos(20, 69))

            yield

    def _update_apply(self) -> Generator[None, None, None]:
        """Draw the apply button when settings have changed."""
        apply_button = MenuButton(
            self._scale.pos(70, 78),
            self._scale.size(12, 4.5),
            "Apply",
            self._surface,
            ButtonAction.APPLY,
            self._scale.text(2.2))

        while self._running:

            checker = [
                self._size_param == InterfaceSettings().size,
                self._fullscreen_param == InterfaceSettings().fullscreen,
                self._cinematics_param == InterfaceSettings().cinematics,
                self._sound_param == InterfaceSettings().sound
            ]

            if not all(checker):
                apply_button.render()

            yield

    def _update_buttons(self) -> Generator[None, None, None]:
        """Create and draw all settings controls."""
        width = self._surface.get_width()
        height = self._scale.pos_height(90)

        size_commands = self._scale.size(25, 5)
        size_exit = self._scale.size(40, 5)

        pos_center = (width / 2) - ((size_commands[0] + size_exit[0] + 60) / 2)
        pos_commands = (pos_center, height)
        pos_exit = (pos_center + 60 + size_commands[0], height)

        button_commands = MenuButton(
            pos_commands,
            size_commands,
            "Commands",
            self._surface,
            ViewAction.COMMANDS,
            color="gray32")

        button_exit = MenuButton(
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
            self._scale.text(1.8))

        arrow_right_res = MenuButton(
            self._scale.pos(80, 32),
            self._scale.size(3, 4),
            ">",
            self._surface,
            ButtonAction.PLUS_RES,
            self._scale.text(1.8))

        arrow_left_fullscreen = MenuButton(
            self._scale.pos(61, 44),
            self._scale.size(3, 4),
            "<",
            self._surface,
            ButtonAction.SWITCH_FULLSCREEN,
            self._scale.text(1.8))

        arrow_right_fullscreen = MenuButton(
            self._scale.pos(80, 44),
            self._scale.size(3, 4),
            ">",
            self._surface,
            ButtonAction.SWITCH_FULLSCREEN,
            self._scale.text(1.8))

        arrow_left_sound = MenuButton(
            self._scale.pos(61, 56),
            self._scale.size(3, 4),
            "<",
            self._surface,
            ButtonAction.MINUS_SOUND,
            self._scale.text(1.8))

        arrow_right_sound = MenuButton(
            self._scale.pos(80, 56),
            self._scale.size(3, 4),
            ">",
            self._surface,
            ButtonAction.PLUS_SOUND,
            self._scale.text(1.8))

        arrow_left_cinematics = MenuButton(
            self._scale.pos(61, 68),
            self._scale.size(3, 4),
            "<",
            self._surface,
            ButtonAction.SWITCH_CINEMATICS,
            self._scale.text(1.8))

        arrow_right_cinematics = MenuButton(
            self._scale.pos(80, 68),
            self._scale.size(3, 4),
            ">",
            self._surface,
            ButtonAction.SWITCH_CINEMATICS,
            self._scale.text(1.8))

        while self._running:

            button_commands.render()
            button_exit.render()

            arrow_left_res.render()
            arrow_right_res.render()
            arrow_left_fullscreen.render()
            arrow_right_fullscreen.render()
            arrow_left_sound.render()
            arrow_right_sound.render()
            arrow_left_cinematics.render()
            arrow_right_cinematics.render()

            yield

    def _get_events(self) -> None:
        """Handle settings controls and navigation events."""
        for event in pg.event.get():
            if event.type == pg.QUIT or event.type == ViewAction.EXIT.value:
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False
            if event.type == ViewAction.MENU.value:
                pg.event.post(pg.event.Event(ViewAction.MENU.value))
                self._running = False
            if event.type == ViewAction.COMMANDS.value:
                commands = Commands(self._surface)
                commands.run()
            if event.type == ButtonAction.MINUS_RES.value:
                self._update_res(1)
            if event.type == ButtonAction.PLUS_RES.value:
                self._update_res(-1)
            if event.type == ButtonAction.MINUS_SOUND.value:
                self._update_sound(-1)
            if event.type == ButtonAction.PLUS_SOUND.value:
                self._update_sound(1)
            if event.type == ButtonAction.SWITCH_CINEMATICS.value:
                self._cinematics_param = not self._cinematics_param
            if event.type == ButtonAction.SWITCH_FULLSCREEN.value:
                self._fullscreen_param = not self._fullscreen_param
            if event.type == ButtonAction.APPLY.value:
                InterfaceSettings().rewrite(
                    self._size_param,
                    self._sound_param,
                    self._cinematics_param,
                    self._fullscreen_param
                )
                InterfaceSettings().load()
                if self._fullscreen_param:
                    self._surface = pg.display.set_mode(
                        InterfaceSettings().size, pg.FULLSCREEN)
                else:
                    self._surface = pg.display.set_mode(
                        InterfaceSettings().size)
                pg.event.post(pg.event.Event(ViewAction.MENU.value))
                self._running = False

    def run(self) -> None:
        """Run the settings screen until the view closes."""
        buttons = self._update_buttons()
        settings = self._draw_settings()
        apply = self._update_apply()
        frame = self._draw_frame()
        title = self._draw_title()

        while self._running:
            self._surface.fill('lightcyan')

            next(title)
            next(frame)
            next(buttons)
            next(settings)
            next(apply)
            self._get_events()
            pg.display.flip()
