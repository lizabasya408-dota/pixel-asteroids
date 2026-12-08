"""Тело — всё, что летает по полю: корабль, ракета, астероид."""

from __future__ import annotations

from src.models.vector import Vector


class Body:
    """Летающий объект: где он, куда летит, как повёрнут и вращается.

    ``pos`` — положение, ``vel`` — скорость (пикселей в секунду),
    ``angle`` — поворот в градусах по часовой стрелке (0 — вверх),
    ``spin`` — скорость вращения в градусах в секунду,
    ``radius`` — радиус круга, которым тело считается при столкновениях.
    """

    def __init__(self, pos: Vector, vel: Vector | None = None,
                 radius: float = 1.0, angle: float = 0.0,
                 spin: float = 0.0) -> None:
        """Создать тело."""
        self.pos = pos
        self.vel = vel if vel is not None else Vector()
        self.radius = radius
        self.angle = angle
        self.spin = spin

    def advance(self, dt: float, width: float, height: float) -> None:
        """Пролететь время ``dt``: сдвинуться и повернуться.

        Новое положение = старое + скорость × время, затем точка
        переносится на поле без краёв. Скорость и вращение при переходе
        через край не меняются.
        """
        self.pos = (self.pos + self.vel * dt).wrapped(width, height)
        self.angle = (self.angle + self.spin * dt) % 360

    def touches(self, other: Body) -> bool:
        """Касаются ли тела: от центра до центра меньше суммы радиусов."""
        return (self.pos - other.pos).length() < self.radius + other.radius
