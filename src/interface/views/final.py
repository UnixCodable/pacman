import pygame as pg
import re

from typing import Generator

from .view_abstract_base import View, ASSETS_PATH
from .leaderboard import Leaderboard
from ..actions.views_actions import ViewAction
from ..buttons import MenuButton
from ...session import GameSession
from ...highscores import HighscoreTable


class Final(View):
    """Display the victory or game-over screen and record scores."""

    def __init__(self, surface: pg.Surface, session: GameSession, won: bool):
        """Create the end screen for the given session result."""
        super().__init__(surface)
        self._running = True
        self._session = session
        self._won = won
        self._table = HighscoreTable("highscores.json")

    def _basic_view(self) -> Generator[None, None, None]:
        """Draw the animated victory or game-over background."""
        title_font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                                  self._scale.text(7))
        if self._won:
            title_text = title_font.render("VICTORY", True, "chartreuse4")
        else:
            title_text = title_font.render("GAME OVER", True, "firebrick2")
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

    def _add_to_highscores(self) -> Generator[None, None, None]:
        """Prompt for a name and save the session score."""
        name: list[str] = []
        name_entered = False
        font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                            self._scale.text(3))
        text = font.render("NAME: " + "..........", True, "white")
        pos_w = self._surface.get_width() / 2 - text.get_width() / 2
        pos_h = self._scale.pos_height(35)
        while self._running:
            if self._session.cheats.used:
                yield
                continue
            while name_entered is False:
                for event in pg.event.get(pg.KEYDOWN):
                    if re.match(r"^[a-zA-Z0-9_]", event.unicode):
                        if len(name) < 10:
                            name.append(event.unicode)
                        text = font.render(
                            "NAME: " + "".join(name).ljust(10, "."),
                            True,
                            "white")
                    if event.key == pg.K_BACKSPACE:
                        if len(name) > 0:
                            name.pop()
                        text = font.render(
                            "NAME: " + "".join(name).ljust(10, "."),
                            True,
                            "white")
                    if event.key == pg.K_RETURN:
                        if len(name) >= 1:
                            name_entered = True
                            self._table.add("".join(name).ljust(10, "."),
                                            self._session.score)
                            self._table.save()
                self._surface.blit(text, (pos_w, pos_h))
                yield
            self._surface.blit(text, (pos_w, pos_h))
            yield

    def _cheaters_word(self) -> Generator[None, None, None]:
        """Show a message refusing leaderboard entry for cheaters."""
        font = pg.font.Font(f"{ASSETS_PATH}/fonts/Emulogic.ttf",
                            self._scale.text(1.7))
        text = font.render("Cheaters don't deserve to be on any leaderboard",
                           True, "white")

        pos_w = self._surface.get_width() / 2 - text.get_width() / 2
        pos_h = self._scale.pos_height(35)

        while self._running:
            self._surface.blit(text, (pos_w, pos_h))
            yield

    def _update_buttons(self) -> Generator[None, None, None]:
        """Draw the leaderboard and menu buttons."""
        width = self._surface.get_width()
        height = self._scale.pos_height(70)

        size_leaderboard = self._scale.size(33, 5)
        size_exit = self._scale.size(40, 5)

        pos_center = (width / 2) - ((size_leaderboard[0] + size_exit[0] + 60)
                                    / 2)
        pos_leaderboard = (pos_center, height)
        pos_exit = (pos_center + 60 + size_leaderboard[0], height)

        self._menu_button_leaderboard = MenuButton(
            pos_leaderboard,
            size_leaderboard,
            "Leaderboard",
            self._surface,
            ViewAction.LEADERBOARD)

        self._menu_button_exit = MenuButton(
            pos_exit,
            size_exit,
            "Return to menu",
            self._surface,
            ViewAction.MENU)

        while self._running:

            self._menu_button_leaderboard.render()
            self._menu_button_exit.render()

            yield

    def _get_events(self) -> None:
        """Handle quit, menu, exit, and leaderboard events."""
        for event in pg.event.get(exclude=pg.KEYDOWN):
            if event.type == pg.QUIT or event.type == ViewAction.EXIT.value:
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False
            if event.type == ViewAction.MENU.value:
                pg.event.post(pg.event.Event(ViewAction.MENU.value))
                self._running = False
            if event.type == ViewAction.LEADERBOARD.value:
                leaderboard = Leaderboard(self._surface)
                leaderboard.run()

    def run(self) -> None:
        """Run the end screen until the view closes."""
        basic_view = self._basic_view()
        add_to_highscores = self._add_to_highscores()
        cheaters_word = self._cheaters_word()
        buttons = self._update_buttons()
        while self._running:
            next(basic_view)
            if self._session.cheats.used:
                next(cheaters_word)
            else:
                next(add_to_highscores)
            next(buttons)
            self._get_events()

            pg.display.flip()
