"""Взрыв — анимация из нескольких кадров."""

from __future__ import annotations

from src import settings
from src.models.vector import Vector


class Blast:
    """Взрыв на месте астероида: номер кадра растёт со временем.

    Кадры меняются ``BLAST_FPS`` раз в секунду. Когда показаны все
    ``BLAST_FRAMES`` кадров, взрыв закончен. ``small`` — взрыв
    маленького астероида, его рисуют уменьшенным.
    """

    def __init__(self, pos: Vector, small: bool = False) -> None:
        """Начать взрыв в точке ``pos`` с первого кадра."""
        self.pos = pos
        self.small = small
        self.frame = 0
        self.timer = 0.0

    @property
    def finished(self) -> bool:
        """Показаны ли все кадры."""
        return self.frame >= settings.BLAST_FRAMES

    def update(self, dt: float) -> None:
        """Прибавить время; каждые 1 / BLAST_FPS секунды — следующий кадр."""
        self.timer += dt
        while self.timer >= 1 / settings.BLAST_FPS:
            self.timer -= 1 / settings.BLAST_FPS
            self.frame += 1
