import pygame as pg

from typing import Generator

from src.config import InterfaceSettings

from .view_abstract_base import View, ASSETS_PATH
from ..actions.views_actions import ViewAction
from ..buttons import MenuButton


class Commands(View):
    """Display the game controls and cheat commands."""

    def __init__(self, surface: pg.Surface):
        """Create the commands view with current interface settings."""
        super().__init__(surface)
        self._running = True
        self._size_param = InterfaceSettings().size
        self._fullscreen_param = InterfaceSettings().fullscreen
        self._sound_param = InterfaceSettings().sound
        self._cinematics_param = InterfaceSettings().cinematics

    def _draw_keys(self) -> Generator[None, None, None]:
        """Draw the key icons for controls and cheats."""

        keys_image = [
            pg.image.load(f"{ASSETS_PATH}/keys/arrow_up.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/arrow_down.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/arrow_left.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/arrow_right.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/escape.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/num_1.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/num_2.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/num_3.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/num_4.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/num_5.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/num_6.png"),
            pg.image.load(f"{ASSETS_PATH}/keys/num_7.png")]

        keys = []

        for k in keys_image:
            keys.append(pg.transform.scale(k, self._scale.size(3, 3)))

        while self._running:
            for index, key in enumerate(keys[:5]):
                self._surface.blit(key, self._scale.pos(80, 27 + (4 * index)))

            for index, key in enumerate(keys[5:]):
                self._surface.blit(key, self._scale.pos(80, 55 + (4 * index)))

            yield

    def _draw_commands(self) -> Generator[None, None, None]:
        """Draw the text descriptions for controls and cheats."""
        font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                            self._scale.text(1.2))

        movement_up = "Movement up".ljust(52, '.')
        movement_down = "Movement down".ljust(52, '.')
        movement_left = "Movement left".ljust(52, '.')
        movement_right = "Movement right".ljust(52, '.')
        pause = "Pause".ljust(52, '.')
        invincibility = "Invincibility".ljust(52, '.')
        freeze = "Freeze ghosts".ljust(52, '.')
        speed = "Speed boost".ljust(52, '.')
        give_life = "Give an extra life".ljust(52, '.')
        skip_level = "Skip current level".ljust(52, '.')
        power = "Trigger super pacgum power".ljust(52, '.')
        add_time = "Add 9999 seconds".ljust(52, '.')
        cheats_title = "Cheats - Requires the option enabled in pause menu."

        movement_up_text = font.render(movement_up, True, "white")
        movement_down_text = font.render(movement_down, True, "white")
        movement_left_text = font.render(movement_left, True, "white")
        movement_right_text = font.render(movement_right, True, "white")
        pause_text = font.render(pause, True, "white")
        invincibility_text = font.render(invincibility, True, "white")
        freeze_text = font.render(freeze, True, "white")
        speed_text = font.render(speed, True, "white")
        give_life_text = font.render(give_life, True, "white")
        skip_level_text = font.render(skip_level, True, "white")
        power_text = font.render(power, True, "white")
        add_time_text = font.render(add_time, True, "white")
        cheats_title_text = font.render(cheats_title, True, "gray45")

        while self._running:

            self._surface.blit(movement_up_text, self._scale.pos(17, 28))
            self._surface.blit(movement_down_text, self._scale.pos(17, 32))
            self._surface.blit(movement_left_text, self._scale.pos(17, 36))
            self._surface.blit(movement_right_text, self._scale.pos(17, 40))
            self._surface.blit(pause_text, self._scale.pos(17, 44))
            self._surface.blit(cheats_title_text, self._scale.pos(17, 50))
            self._surface.blit(invincibility_text, self._scale.pos(17, 56))
            self._surface.blit(freeze_text, self._scale.pos(17, 60))
            self._surface.blit(speed_text, self._scale.pos(17, 64))
            self._surface.blit(give_life_text, self._scale.pos(17, 68))
            self._surface.blit(skip_level_text, self._scale.pos(17, 72))
            self._surface.blit(power_text, self._scale.pos(17, 76))
            self._surface.blit(add_time_text, self._scale.pos(17, 80))

            yield

    def _draw_title(self) -> Generator[None, None, None]:
        """Draw the animated commands title."""
        title_font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                                  self._scale.text(7))
        title_text = title_font.render("COMMANDS", True, "darkgoldenrod1")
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

    def _draw_frame(self) -> Generator[None, None, None]:
        """Draw the panel frame behind the commands."""
        surface_w = self._surface.get_width()

        frame_size = self._scale.size(70, 60)
        frame_pos = (surface_w / 2 - frame_size[0] / 2,
                     self._scale.pos_height(25))
        frame = pg.Rect(frame_pos, frame_size)

        while self._running:
            pg.draw.rect(self._surface, "gray17", frame, border_radius=20)
            pg.draw.rect(self._surface, "goldenrod1", frame, 10, 20)

            yield

    def _update_buttons(self) -> Generator[None, None, None]:
        """Draw the return button."""
        width = self._surface.get_width()

        size_return = self._scale.size(25, 5)

        pos_center = (
            (width / 2) - ((size_return[0]) / 2),
            self._scale.pos_height(90)
        )

        button_return = MenuButton(
            pos_center,
            size_return,
            "Return",
            self._surface,
            ViewAction.EXIT,
            color="gray32")

        while self._running:

            button_return.render()

            yield

    def _get_events(self) -> None:
        """Handle quit and exit events for the commands view."""
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False
            if event.type == ViewAction.EXIT.value:
                self._running = False

    def run(self) -> None:
        """Run the commands screen until the view closes."""
        buttons = self._update_buttons()
        commands = self._draw_commands()
        keys = self._draw_keys()
        frame = self._draw_frame()
        title = self._draw_title()

        while self._running:
            self._surface.fill('lightcyan')

            next(title)
            next(frame)
            next(buttons)
            next(commands)
            next(keys)
            self._get_events()
            pg.display.flip()
