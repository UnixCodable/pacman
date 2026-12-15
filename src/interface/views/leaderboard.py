import pygame as pg

from typing import Generator

from .view_abstract_base import View, ASSETS_PATH
from ..actions.views_actions import ViewAction
from ..buttons import MenuButton
from ...highscores import HighscoreTable


class Leaderboard(View):
    """Display the saved high-score table."""

    def __init__(self, surface: pg.Surface):
        """Create the leaderboard view and load saved scores."""
        super().__init__(surface)
        self._running = True
        self._table = HighscoreTable("highscores.json")

    def _draw_title(self) -> Generator[None, None, None]:
        """Draw the animated leaderboard title."""
        title_font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                                  self._scale.text(7))
        title_text = title_font.render("LEADERBOARD", True, "darkgoldenrod1")
        title_w = title_text.get_width()

        animation = "up"
        variant_h = self._scale.pos_height(15)
        time = pg.time.Clock()
        last_time = time.tick()
        current_time = last_time

        while self._running:

            self._surface.fill("darkslategrey")
            current_time += time.tick(60)

            if animation == "down" and variant_h >= self._scale.pos_height(16):
                animation = "up"
            elif animation == "up" and variant_h <= self._scale.pos_height(14):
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

    def _update_buttons(self) -> Generator[None, None, None]:
        """Draw the return button."""
        width = self._surface.get_width()
        height = self._scale.pos_height(80)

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

    def _draw_scores(self) -> Generator[None, None, None]:
        """Draw each stored high-score entry."""
        font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                            self._scale.text(1.8))
        while self._running:
            for index, data in enumerate(self._table.entries):
                score = data.score
                name = data.name
                pos = (index + 1) * self._scale.pos_height(4)
                text = (str(index + 1) + '. ' +
                        name.ljust(20 - len(str(score)), '.') + str(score))
                surface = font.render(text, True, "white")
                pos_w = self._surface.get_width() / 2 - surface.get_width() / 2
                self._surface.blit(surface,
                                   (pos_w, self._scale.pos_height(33) + pos))
            yield

    def _get_events(self) -> None:
        """Handle quit and exit events for the leaderboard."""
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False
                break
            if event.type == ViewAction.EXIT.value:
                self._running = False

    def run(self) -> None:
        """Run the leaderboard screen until the view closes."""
        title = self._draw_title()
        buttons = self._update_buttons()
        scores = self._draw_scores()
        while self._running:
            next(title)
            next(buttons)

            if len(self._table.entries) == 0:
                self._get_events()
                pg.display.flip()
                continue

            next(scores)

            self._get_events()
            pg.display.flip()
