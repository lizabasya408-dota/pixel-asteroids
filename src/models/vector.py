"""Двумерный вектор: положение или скорость на плоскости."""

from __future__ import annotations

import math


class Vector:
    """Пара чисел (x, y) с арифметикой, как в школьной геометрии.

    Векторы можно складывать (``a + b``), вычитать (``a - b``)
    и умножать на число (``v * 2``). Объект не меняется: каждая
    операция возвращает новый вектор.
    """

    __slots__ = ("x", "y")

    def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
        """Создать вектор с координатами ``x`` и ``y``."""
        self.x = x
        self.y = y

    @classmethod
    def from_angle(cls, angle: float, length: float = 1.0) -> Vector:
        """Вектор длины ``length`` в направлении ``angle`` градусов.

        Угол 0 — вверх, дальше по часовой стрелке. Ось Y экрана
        направлена вниз, поэтому «вверх» — это (0, −1), а в общем
        случае (sin угла, −cos угла).
        """
        rad = math.radians(angle)
        return cls(math.sin(rad) * length, -math.cos(rad) * length)

    def __add__(self, other: Vector) -> Vector:
        """Сумма векторов."""
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector) -> Vector:
        """Разность векторов."""
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, k: float) -> Vector:
        """Вектор, умноженный на число."""
        return Vector(self.x * k, self.y * k)

    def __eq__(self, other: object) -> bool:
        """Векторы равны, если равны обе координаты."""
        return (isinstance(other, Vector)
                and (self.x, self.y) == (other.x, other.y))

    def __repr__(self) -> str:
        """Запись для отладки: Vector(1.0, 2.0)."""
        return f"Vector({self.x}, {self.y})"

    def length(self) -> float:
        """Длина вектора по теореме Пифагора."""
        return math.hypot(self.x, self.y)

    def with_length(self, length: float) -> Vector:
        """Вектор того же направления, но заданной длины."""
        current = self.length()
        if current == 0:
            return Vector()
        return self * (length / current)

    def wrapped(self, width: float, height: float) -> Vector:
        """Точка, перенесённая на поле без краёв.

        Остаток от деления «заворачивает» координату: при ширине 840
        x = 845 превращается в 5, а x = −3 — в 837.
        """
        return Vector(self.x % width, self.y % height)
