"""Астероид."""

from __future__ import annotations

from src import settings
from src.models.body import Body
from src.models.vector import Vector


class Rock(Body):
    """Астероид: летит и вращается со своими случайными скоростями.

    ``size`` — "big" или "small", ``kind`` — номер вида (строка
    в тайловом листе: сиреневый, рыжий или голубой камень).
    Друг с другом астероиды не сталкиваются, а пролетают насквозь.
    """

    def __init__(self, pos: Vector, vel: Vector, spin: float, size: str,
                 kind: int, angle: float = 0.0) -> None:
        """Создать астероид размера ``size`` вида ``kind``."""
        super().__init__(pos, vel, settings.ROCK_RADIUS[size], angle, spin)
        self.size = size
        self.kind = kind
