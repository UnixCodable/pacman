import pygame as pg

from pyvidplayer2 import Video  # type: ignore[import-untyped]

from .view_abstract_base import View
from ..actions.views_actions import ViewAction


class Cinematics(View):
    """Play an intro or outro video on the game surface."""

    def __init__(self,
                 video: Video,
                 surface: pg.Surface,
                 speed: float = 1,
                 begin_frame: int = 1,
                 end_frame: int | None = None):
        """Prepare playback for the given surface and frame range."""

        super().__init__(surface)

        self._video: Video = video
        self._video.set_speed(speed)
        self._video.seek_frame(begin_frame)
        self._end_frame = end_frame if end_frame else 0

    def _get_events(self) -> None:
        """Handle quit requests and Escape skips during playback."""
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self._video.stop()
                pg.event.post(pg.event.Event(ViewAction.EXIT.value))
                self._running = False
            if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                self._video.set_speed(1)
                if self._end_frame > 0:
                    self._video.seek_frame(self._end_frame - 2)
                else:
                    self._video.seek_frame(self._video.frame_count - 2)

    def run(self) -> None:
        """Play the video until it ends or the view stops."""
        self._video.resize(self._surface.get_size())
        while self._running:
            if self._video.frame == self._end_frame:
                break
            self._get_events()
            self._video.draw(self._surface, (0, 0))
            pg.display.update()
        self._video.stop()
