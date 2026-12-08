"""Корабль игрока."""

from __future__ import annotations

from src import settings
from src.models.body import Body
from src.models.vector import Vector


class Ship(Body):
    """Корабль: поворачивается, разгоняется, тормозит, стреляет из носа.

    ``engine_on`` — горит ли двигатель (от этого зависит картинка),
    ``shield`` — сколько секунд ещё действует защита после появления,
    ``reload`` — сколько секунд ждать до следующего выстрела.
    """

    def __init__(self, pos: Vector) -> None:
        """Поставить неподвижный корабль носом вверх в точку ``pos``."""
        super().__init__(pos, radius=settings.SHIP_RADIUS)
        self.engine_on = False
        self.shield = settings.SHIELD_TIME
        self.reload = 0.0

    def steer(self, direction: int, dt: float) -> None:
        """Повернуть: ``direction`` = −1 — влево, +1 — вправо."""
        self.angle = (self.angle + direction * settings.TURN_RATE * dt) % 360

    def burn(self, dt: float) -> None:
        """Двигатель включён: ускоряемся в сторону носа.

        Скорость не может стать больше ``TOP_SPEED``: если стала,
        укорачиваем вектор скорости, сохраняя его направление.
        """
        self.engine_on = True
        push = Vector.from_angle(self.angle, settings.THRUST * dt)
        self.vel = self.vel + push
        if self.vel.length() > settings.TOP_SPEED:
            self.vel = self.vel.with_length(settings.TOP_SPEED)

    def coast(self, dt: float) -> None:
        """Двигатель выключен: среда тормозит корабль до полной остановки.

        Каждую секунду скорость уменьшается на ``COAST_DECEL``
        (равнозамедленное движение). Когда она доходит до нуля,
        корабль стоит и дальше не движется.
        """
        self.engine_on = False
        speed = max(0.0, self.vel.length() - settings.COAST_DECEL * dt)
        self.vel = self.vel.with_length(speed)

    def nose(self) -> Vector:
        """Точка носа: на ``NOSE`` пикселей впереди центра."""
        return self.pos + Vector.from_angle(self.angle, settings.NOSE)

    def count_down(self, dt: float) -> None:
        """Уменьшить таймеры защиты и перезарядки (не ниже нуля)."""
        self.shield = max(0.0, self.shield - dt)
        self.reload = max(0.0, self.reload - dt)
