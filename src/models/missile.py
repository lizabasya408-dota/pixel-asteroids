"""Ракета."""

from __future__ import annotations

from src import settings
from src.models.body import Body
from src.models.vector import Vector


class Missile(Body):
    """Ракета: летит прямо с постоянной скоростью и живёт недолго.

    ``age`` — сколько секунд ракета уже летит. Когда возраст доходит
    до ``MISSILE_LIFE``, ракета исчезает.
    """

    def __init__(self, pos: Vector, angle: float) -> None:
        """Выпустить ракету из точки ``pos`` в направлении ``angle``."""
        vel = Vector.from_angle(angle, settings.MISSILE_SPEED)
        super().__init__(pos, vel, settings.MISSILE_RADIUS, angle)
        self.age = 0.0

    @property
    def expired(self) -> bool:
        """Закончилось ли время жизни ракеты."""
        return self.age >= settings.MISSILE_LIFE

    def advance(self, dt: float, width: float, height: float) -> None:
        """Пролететь время ``dt`` и стать на ``dt`` старше."""
        super().advance(dt, width, height)
        self.age += dt
