import pygame as pg

from typing import Generator
from itertools import cycle
from time import time

from src.interface.views.commands import Commands

from .view_abstract_base import View, ASSETS_PATH
from .final import Final
from ..actions.views_actions import ViewAction
from ..buttons import MenuButton
from ...game import GameState
from ...cheats import Cheat
from ...session import GameSession
from ...config import ConfigParser, InterfaceSettings
from ...maze import Direction
from ...ghost import FRIGHTENED_SLOWDOWN


class Game(View):
    """Render and control the main gameplay view."""

    def __init__(self, surface: pg.Surface):
        """Create the game view with a config and session."""

        super().__init__(surface)

        self._running = True
        self._config = ConfigParser().load_config("config.json")
        self._session = GameSession(self._config)
        self._accumulated = 0
        self._sound = pg.mixer.Sound("src/interface/assets/sounds/game.mp3")
        self._sound.set_volume(InterfaceSettings().sound / 10)
        self._given_lives = 0
        self._skipped_level = 0
        self._powered_up = 0
        self._added_time = 0

    def _calc_pos(self,
                  pos: tuple[float, float],
                  direction: Direction | None,
                  accumulator: float,
                  time_interval: float) -> tuple[float, float]:
        """Interpolate a sprite position between cells."""

        case_interval = self._tile_size * 2
        interval = case_interval * (accumulator / time_interval)

        if direction == Direction.EAST:
            n_pos = (pos[0] + interval, pos[1])
        elif direction == Direction.WEST:
            n_pos = (pos[0] - interval, pos[1])
        elif direction == Direction.NORTH:
            n_pos = (pos[0], pos[1] - interval)
        elif direction == Direction.SOUTH:
            n_pos = (pos[0], pos[1] + interval)
        else:
            n_pos = (pos[0], pos[1])

        return n_pos

    def _draw_pellets(self) -> Generator[None, None, None]:
        """Draw the remaining pacgums and super pacgums."""
        pellet_frame = pg.image.load(f'{ASSETS_PATH}/items/tile_0009.png')
        power_frame = pg.image.load(f'{ASSETS_PATH}/items/tile_0010.png')
        pellet_frame = pellet_frame.convert_alpha()
        pellet_frame = pg.transform.scale(pellet_frame,
                                          (self._tile_size, self._tile_size))
        power_frame = power_frame.convert_alpha()
        power_frame = pg.transform.scale(power_frame,
                                         (self._tile_size, self._tile_size))

        while self._running:

            for pos in self._session.game.pacgums:
                pos_scaled = (pos[0] * self._tile_size * 2 + self._tile_size,
                              pos[1] * self._tile_size * 2 + self._tile_size)
                self._surface.blit(pellet_frame, pos_scaled)

            for pos in self._session.game.super_pacgums:
                pos_scaled = (pos[0] * self._tile_size * 2 + self._tile_size,
                              pos[1] * self._tile_size * 2 + self._tile_size)
                self._surface.blit(power_frame, pos_scaled)

            yield

    def _draw_ghost(self, maze: pg.Surface,
                    ghost_number: int) -> Generator[None, None, None]:
        """Animate and draw one ghost with its face or frightened state."""

        ghost = [
            pg.image.load(f'{ASSETS_PATH}/ghost/{ghost_number}/tile_0001.png'),
            pg.image.load(f'{ASSETS_PATH}/ghost/{ghost_number}/tile_0002.png'),
            pg.image.load(f'{ASSETS_PATH}/ghost/{ghost_number}/tile_0003.png'),
            pg.image.load(f'{ASSETS_PATH}/ghost/{ghost_number}/tile_0002.png'),
        ]

        frightened = [
            pg.image.load(f'{ASSETS_PATH}/ghost/frightened/tile_0001.png'),
            pg.image.load(f'{ASSETS_PATH}/ghost/frightened/tile_0002.png'),
            pg.image.load(f'{ASSETS_PATH}/ghost/frightened/tile_0003.png'),
            pg.image.load(f'{ASSETS_PATH}/ghost/frightened/tile_0002.png'),
        ]

        faces = [
            pg.image.load(f'{ASSETS_PATH}/faces/face_0001.png'),
            pg.image.load(f'{ASSETS_PATH}/faces/face_0002.png'),
            pg.image.load(f'{ASSETS_PATH}/faces/face_0003.png'),
            pg.image.load(f'{ASSETS_PATH}/faces/face_0004.png'),
            pg.image.load(f'{ASSETS_PATH}/faces/face_0005.png'),
            pg.image.load(f'{ASSETS_PATH}/faces/face_0006.png')
        ]

        ghost_sequence = cycle(ghost)
        frightened_sequence = cycle(frightened)
        face_sequence = cycle(faces)
        for _ in range(ghost_number):
            next(face_sequence)
        last_animation = 0.0
        last_face = 0.0
        # last_pos = self._session.game.ghosts[ghost_number].position
        # accumulator = 0

        while self._running:
            entity = self._session.game.ghosts[ghost_number]
            frightened_status = entity.frightened

            pos = entity.position
            pos_scaled = (pos[0] * self._tile_size * 2 + self._tile_size,
                          pos[1] * self._tile_size * 2 + self._tile_size)

            accumulator = entity.accumulator
            move_interval = entity.move_interval

            direction = entity.direction
            if frightened_status:
                exact_pos = self._calc_pos(
                    pos_scaled,
                    direction,
                    accumulator,
                    move_interval * FRIGHTENED_SLOWDOWN)
            else:
                exact_pos = self._calc_pos(
                    pos_scaled, direction, accumulator, move_interval)

            current_time = time() / 1000

            if current_time - 0.00007 > last_animation:
                if frightened_status:
                    ghost_frame = next(frightened_sequence)
                    next(ghost_sequence)
                else:
                    ghost_frame = next(ghost_sequence)
                    next(frightened_sequence)
                ghost_frame = pg.transform.scale(
                    ghost_frame,
                    (self._tile_size, self._tile_size)
                )
                last_animation = current_time

            if current_time - 0.007 > last_face:
                face = next(face_sequence)
                face = pg.transform.scale(
                                    face,
                                    (self._tile_size, self._tile_size)
                                )
                last_face = current_time

            if not frightened_status:
                ghost_frame.blit(face, (0, 0))
            self._surface.blit(ghost_frame, exact_pos)

            yield

    def _draw_pacman(self, maze: pg.Surface) -> Generator[None, None, None]:
        """Animate and draw Pac-Man in its current direction."""
        pacman = [
            pg.transform.scale(
                pg.image.load(f'{ASSETS_PATH}/pacman/tile_0001.png'),
                (self._tile_size, self._tile_size)),
            pg.transform.scale(
                pg.image.load(f'{ASSETS_PATH}/pacman/tile_0002.png'),
                (self._tile_size, self._tile_size)),
            pg.transform.scale(
                pg.image.load(f'{ASSETS_PATH}/pacman/tile_0003.png'),
                (self._tile_size, self._tile_size)),
            pg.transform.scale(
                pg.image.load(f'{ASSETS_PATH}/pacman/tile_0002.png'),
                (self._tile_size, self._tile_size)),
        ]

        player = self._session.game.player
        game = self._session.game

        pacman_sequence = cycle(pacman)
        last_dir = Direction.EAST
        last_time = 0.0

        while self._running:
            accumulator = game.accumulator

            pos = player.position
            pos_scaled = (pos[0] * self._tile_size * 2 + self._tile_size,
                          pos[1] * self._tile_size * 2 + self._tile_size)

            current_time = time() / 1000
            direction = player.direction
            exact_pos = self._calc_pos(
                pos_scaled, direction, accumulator, game.player_interval)

            if current_time - 0.00007 > last_time:
                pacman_frame = next(pacman_sequence)
                if direction is None:
                    direction = last_dir
                if direction == Direction.WEST:
                    pacman_frame = pg.transform.flip(pacman_frame, 1, 0)
                    last_dir = Direction.WEST
                elif direction == Direction.NORTH:
                    pacman_frame = pg.transform.rotate(pacman_frame, 90)
                    last_dir = Direction.NORTH
                elif direction == Direction.SOUTH:
                    pacman_frame = pg.transform.rotate(pacman_frame, 270)
                    last_dir = Direction.SOUTH
                else:
                    last_dir = Direction.EAST
                last_time = current_time

            self._surface.blit(pacman_frame, exact_pos)

            yield

    def _draw_maze(self) -> pg.Surface:
        """Build and scale the maze surface from its walls."""
        width = self._session.game.maze.width
        height = self._session.game.maze.height

        walls = {
            1: pg.image.load(f"{ASSETS_PATH}/map/tile_0067.png"),
            2: pg.image.load(f"{ASSETS_PATH}/map/tile_0087.png"),
            3: pg.image.load(f"{ASSETS_PATH}/map/tile_0080.png"),
            4: pg.image.load(f"{ASSETS_PATH}/map/tile_0068.png"),
            5: pg.image.load(f"{ASSETS_PATH}/map/tile_0063.png"),
            6: pg.image.load(f"{ASSETS_PATH}/map/tile_0101.png"),
            7: pg.image.load(f"{ASSETS_PATH}/map/tile_0091.png"),
            8: pg.image.load(f"{ASSETS_PATH}/map/tile_0086.png"),
            9: pg.image.load(f"{ASSETS_PATH}/map/tile_0061.png"),
            10: pg.image.load(f"{ASSETS_PATH}/map/tile_0099.png"),
            11: pg.image.load(f"{ASSETS_PATH}/map/tile_0071.png"),
            12: pg.image.load(f"{ASSETS_PATH}/map/tile_0100.png"),
            13: pg.image.load(f"{ASSETS_PATH}/map/tile_0072.png"),
            14: pg.image.load(f"{ASSETS_PATH}/map/tile_0090.png"),
            15: pg.image.load(f"{ASSETS_PATH}/map/tile_0219.png"),
        }

        tile_size = 16
        surface = pg.Surface((width * tile_size * 2 + tile_size,
                              height * tile_size * 2 + tile_size), pg.SRCALPHA)
        surface.fill(
            'gray17',
            pg.Rect(5, 5, surface.get_width() - 10, surface.get_height() - 10)
        )
        walls_pos = self._session.game.maze.walls
        intersection = {}

        for y in range(height + 1):
            for x in range(width + 1):
                intersection.update({(x, y): 0})

        for pos_y in range(len(walls_pos)):
            for pos_x, wall in enumerate(walls_pos[pos_y]):
                y = tile_size + (pos_y * tile_size * 2)
                x = tile_size + (pos_x * tile_size * 2)
                for w in wall:
                    if w == Direction.EAST:
                        surface.blit(walls[3], (x + tile_size, y))
                        try:
                            temp = intersection[(pos_x + 1, pos_y)] + 1
                            intersection.update({(pos_x + 1, pos_y): temp})
                            temp = intersection[(pos_x + 1, pos_y + 1)] + 10
                            intersection.update({(pos_x + 1, pos_y + 1): temp})
                        except KeyError:
                            pass
                    elif w == Direction.WEST:
                        surface.blit(walls[3], (x - tile_size, y))
                        try:
                            temp = intersection[(pos_x, pos_y)] + 1
                            intersection.update({(pos_x, pos_y): temp})
                            temp = intersection[(pos_x, pos_y + 1)] + 10
                            intersection.update({(pos_x, pos_y + 1): temp})
                        except KeyError:
                            pass
                    elif w == Direction.NORTH:
                        surface.blit(walls[12], (x, y - tile_size))
                        try:
                            temp = intersection[(pos_x, pos_y)] + 1000
                            intersection.update({(pos_x, pos_y): temp})
                            temp = intersection[(pos_x + 1, pos_y)] + 100
                            intersection.update({(pos_x + 1, pos_y): temp})
                        except KeyError:
                            pass
                    elif w == Direction.SOUTH:
                        surface.blit(walls[12], (x, y + tile_size))
                        try:
                            temp = intersection[(pos_x, pos_y + 1)] + 1000
                            intersection.update({(pos_x, pos_y + 1): temp})
                            temp = intersection[(pos_x + 1, pos_y + 1)] + 100
                            intersection.update({(pos_x + 1, pos_y + 1): temp})
                        except KeyError:
                            pass

        for pos, inter in intersection.items():
            x = pos[0] * tile_size * 2
            y = pos[1] * tile_size * 2
            binary = int('0b' + str(inter).replace('2', '1'), 2)
            try:
                surface.blit(walls[binary], (x, y))
            except KeyError:
                pass

        self._maze_scale = self._scale.maze(surface)
        self._tile_size = tile_size * self._maze_scale
        surface = pg.transform.scale_by(surface,
                                        self._maze_scale).convert_alpha()

        return surface

    def _update_hud(self, maze: pg.Surface) -> Generator[None, None, None]:
        """Draw the score, time, lives, level, and cheats panel."""
        maze_width = maze.get_width()
        screen_width = self._surface.get_width()
        screen_height = self._surface.get_height()

        level_font = pg.font.Font("src/interface/assets/fonts/Emulogic.ttf",
                                  self._scale.text(2.5))
        second_font = pg.font.Font("src/interface/assets/fonts/Emulogic.ttf",
                                   self._scale.text(1.5))
        third_font = pg.font.Font("src/interface/assets/fonts/Emulogic.ttf",
                                  self._scale.text(1))

        level_text = level_font.render(f"LEVEL {self._session.level_number}",
                                       1, "white")

        hud_size = (screen_width - maze_width, screen_height)
        level_pos = (
            (hud_size[0] / 2 - level_text.get_width() / 2) + maze_width,
            self._scale.pos_height(3))
        time_pos = (maze_width + 30, self._scale.pos_height(15))
        score_pos = (maze_width + 30, self._scale.pos_height(22))
        life_asset = pg.image.load(f"{ASSETS_PATH}/pacman/tile_0002.png")
        life_asset = pg.transform.scale(life_asset,
                                        (self._tile_size, self._tile_size))

        cheats_panel = pg.Rect((maze_width + 30, self._scale.pos_height(38)),
                               (self._scale.size(45, 60)))

        while self._running:
            score_text = second_font.render(
                f"Score: {self._session.score}",
                1, "white")
            time_text = second_font.render(
                f"Time left: {round(self._session.time_left)}",
                1, "white")

            for lives in range(self._session.lives):
                life_pos = (maze_width + 30 + (life_asset.get_width() * lives),
                            self._scale.pos_height(28))
                self._surface.blit(life_asset, life_pos)
            self._surface.blit(time_text, time_pos)
            self._surface.blit(score_text, score_pos)
            self._surface.blit(level_text, level_pos)

            if self._session.cheats.enabled:
                pg.draw.rect(self._surface, "gray30", cheats_panel, 0, 20)
                pg.draw.rect(self._surface, "darkorchid4", cheats_panel, 5, 20)
                pg.draw.line(
                    self._surface,
                    "darkorchid4",
                    (maze_width + 30, self._scale.pos_height(46)),
                    (screen_width, self._scale.pos_height(46)),
                    5,
                )
                title = second_font.render("CHEATS PANEL", True, "white")
                invincible_status = (
                    "On" if self._session.cheats.invincible else "Off"
                )
                invincible = third_font.render(
                    "Invicibility".ljust(18, '.') + invincible_status,
                    True, "white"
                )
                freeze_status = (
                    "On" if self._session.cheats.freeze_ghosts else "Off"
                )
                freeze = third_font.render(
                    "Freezed ghosts".ljust(18, '.') + freeze_status,
                    True, "white"
                )
                speed_status = (
                    "On" if self._session.cheats.speed_boost else "Off"
                )
                speed = third_font.render(
                    "Speed boost".ljust(18, '.') + speed_status,
                    True, "white"
                )
                life = third_font.render(
                    "Given lives".ljust(18, '.') + str(self._given_lives),
                    True, "white"
                )
                skipped = third_font.render(
                    "Skipped levels".ljust(18, '.')
                    + str(self._skipped_level),
                    True, "white"
                )
                power = third_font.render(
                    "Given powers".ljust(18, '.') + str(self._powered_up),
                    True, "white"
                )
                self._surface.blit(
                    title, (maze_width + 45, self._scale.pos_height(41)))
                self._surface.blit(
                    invincible,
                    (maze_width + 45, self._scale.pos_height(50)))
                self._surface.blit(
                    freeze, (maze_width + 45, self._scale.pos_height(55)))
                self._surface.blit(
                    speed, (maze_width + 45, self._scale.pos_height(60)))
                self._surface.blit(
                    life, (maze_width + 45, self._scale.pos_height(65)))
                self._surface.blit(
                    skipped, (maze_width + 45, self._scale.pos_height(70)))
                self._surface.blit(
                    power, (maze_width + 45, self._scale.pos_height(75)))

            yield

    def _pause_menu(self) -> Generator[None, None, None]:
        """Draw the pause menu overlay and its buttons."""
        x, y = self._scale.size(50, 70)
        surface_w = self._surface.get_width()
        surface_h = self._surface.get_height()

        continue_button_size = self._scale.size(24, 6)
        commands_button_size = self._scale.size(24, 6)
        cheats_on_button_size = self._scale.size(28, 6)
        cheats_off_button_size = self._scale.size(30, 6)
        exit_button_size = self._scale.size(34, 6)

        continue_button_pos = (surface_w / 2 - continue_button_size[0] / 2,
                               surface_h / 2 - y / 1.8 + y / 5)
        commands_button_pos = (surface_w / 2 - commands_button_size[0] / 2,
                               surface_h / 2 - y / 1.8 + y / 5 * 2)
        cheats_on_button_pos = (surface_w / 2 - cheats_on_button_size[0] / 2,
                                surface_h / 2 - y / 1.8 + y / 5 * 3)
        cheats_off_button_pos = (surface_w / 2 - cheats_off_button_size[0] / 2,
                                 surface_h / 2 - y / 1.8 + y / 5 * 3)
        exit_button_pos = (surface_w / 2 - exit_button_size[0] / 2,
                           surface_h / 2 - y / 1.8 + y / 5 * 4)

        continue_button = MenuButton(
            continue_button_pos,
            continue_button_size,
            "Continue",
            self._surface,
            ViewAction.CONTINUE)

        cheats_on_button = MenuButton(
            cheats_on_button_pos,
            cheats_on_button_size,
            "Cheats: On",
            self._surface,
            ViewAction.TRIGGER_CHEATS)

        cheats_off_button = MenuButton(
            cheats_off_button_pos,
            cheats_off_button_size,
            "Cheats: Off",
            self._surface,
            ViewAction.TRIGGER_CHEATS)

        commands_button = MenuButton(
            commands_button_pos,
            commands_button_size,
            "Commands",
            self._surface,
            ViewAction.COMMANDS)

        exit_button = MenuButton(
            exit_button_pos,
            exit_button_size,
            "Exit to menu",
            self._surface,
            ViewAction.EXIT)

        left_pos = surface_w / 2 - (x / 2)
        top_pos = surface_h / 2 - (y / 2)
        zone = pg.Surface((x, y), pg.SRCALPHA).convert_alpha()

        while self._running:

            pg.draw.rect(zone, "gray17", (0, 0, x, y), border_radius=20)
            pg.draw.rect(zone, "yellow", (0, 0, x, y), 15, 20)
            self._surface.blit(zone, (left_pos, top_pos))
            if self._session.cheats.enabled:
                cheats_on_button.render()
            else:
                cheats_off_button.render()
            continue_button.render()
            commands_button.render()
            exit_button.render()

            yield

    def _get_events(self) -> None:
        """Handle gameplay input, pause, cheats, and commands events."""
        # while self._running:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False
            if event.type == ViewAction.EXIT.value:
                pg.event.post(pg.event.Event(ViewAction.MENU.value))
                self._running = False
            if event.type == ViewAction.CONTINUE.value:
                self._session.toggle_pause()
            if event.type == ViewAction.COMMANDS.value:
                commands = Commands(self._surface)
                commands.run()
            if event.type == ViewAction.TRIGGER_CHEATS.value:
                self._session.toggle_cheat_mode()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_RIGHT:
                    self._session.set_direction(Direction.EAST)
                if event.key == pg.K_LEFT:
                    self._session.set_direction(Direction.WEST)
                if event.key == pg.K_UP:
                    self._session.set_direction(Direction.NORTH)
                if event.key == pg.K_DOWN:
                    self._session.set_direction(Direction.SOUTH)
                if event.key == pg.K_1 and self._session.cheats:
                    msg = self._session.apply_cheat(Cheat.INVINCIBLE)
                    print(msg)
                if event.key == pg.K_2 and self._session.cheats:
                    msg = self._session.apply_cheat(Cheat.FREEZE_GHOSTS)
                    print(msg)
                if event.key == pg.K_3 and self._session.cheats:
                    msg = self._session.apply_cheat(Cheat.SPEED_BOOST)
                    print(msg)
                if event.key == pg.K_4 and self._session.cheats:
                    self._given_lives += 1
                    msg = self._session.apply_cheat(Cheat.EXTRA_LIFE)
                    print(msg)
                if event.key == pg.K_5 and self._session.cheats:
                    self._skipped_level += 1
                    msg = self._session.apply_cheat(Cheat.SKIP_LEVEL)
                    print(msg)
                if event.key == pg.K_6 and self._session.cheats:
                    self._powered_up += 1
                    msg = self._session.apply_cheat(Cheat.POWER_UP)
                    print(msg)
                if event.key == pg.K_7 and self._session.cheats:
                    self._added_time += 1
                    msg = self._session.apply_cheat(Cheat.LOW_TIME)
                    print(msg)
                if event.key == pg.K_ESCAPE:
                    self._session.toggle_pause()

    def run(self) -> None:
        """Run the gameplay loop until the session ends or leaves."""

        state = self._session.game.state
        pg.mixer.Channel(2).play(self._sound, loops=10000)

        while self._running:

            maze = self._draw_maze()
            pacman = self._draw_pacman(maze)
            pellet = self._draw_pellets()
            pause_menu = self._pause_menu()
            hud = self._update_hud(maze)
            ghosts = []
            for ghost in range(len(self._session.game.ghosts)):
                ghosts.append(self._draw_ghost(maze, ghost))

            clock = pg.time.Clock()

            while self._running:
                state = self._session.state
                self._dt = clock.tick(60) / 1000
                if state == GameState.LEVEL_WON:
                    self._session.update(self._dt)
                    state = self._session.state
                    break
                if state == GameState.GAME_OVER:
                    Final(self._surface, self._session, False).run()
                    pg.event.post(pg.event.Event(ViewAction.MENU.value))
                    self._running = False
                    break
                if state == GameState.VICTORY:
                    Final(self._surface, self._session, True).run()
                    pg.event.post(pg.event.Event(ViewAction.MENU.value))
                    self._running = False
                    break
                self._surface.fill('mediumpurple4')
                self._surface.blit(maze, (0, 0))
                next(hud)
                next(pellet)
                for ghost_gen in ghosts:
                    next(ghost_gen)
                next(pacman)
                if state == GameState.PAUSED:
                    next(pause_menu)
                self._session.update(self._dt)
                self._get_events()
                pg.display.flip()
