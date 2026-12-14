import pygame as pg
from enum import Enum


class ButtonAction(Enum):
    """Enum inherited class that keep a list of actions
    with random generated numbers for pygame.event.
    """
    APPLY = pg.event.custom_type()
    MINUS_RES = pg.event.custom_type()
    PLUS_RES = pg.event.custom_type()
    SWITCH_CINEMATICS = pg.event.custom_type()
    SWITCH_FULLSCREEN = pg.event.custom_type()
    MINUS_SOUND = pg.event.custom_type()
    PLUS_SOUND = pg.event.custom_type()
