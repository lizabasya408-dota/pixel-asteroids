"""Появление новых астероидов."""

from __future__ import annotations

import random

from src import settings
from src.models.rock import Rock
from src.models.vector import Vector


class Spawner:
    """Через равные промежутки времени создаёт астероид в случайном месте.

    Чем больше очков, тем короче промежуток — игра постепенно
    становится сложнее.
    """

    def __init__(self, rng: random.Random) -> None:
        """Запомнить генератор случайных чисел; первый камень — сразу."""
        self.rng = rng
        self.timer = 0.0

    def reset(self) -> None:
        """Начать отсчёт заново (в начале новой игры)."""
        self.timer = 0.0

    @staticmethod
    def interval(score: int) -> float:
        """Пауза между астероидами при счёте ``score``, секунд."""
        return max(settings.SPAWN_FASTEST,
                   settings.SPAWN_EVERY - settings.SPAWN_RAMP * score)

    def update(self, dt: float, score: int, rocks_now: int,
               ship_pos: Vector) -> Rock | None:
        """Отсчитать время. Если пора — вернуть новый астероид, иначе None."""
        self.timer -= dt
        if self.timer > 0:
            return None
        self.timer = self.interval(score)
        if rocks_now >= settings.ROCK_LIMIT:
            return None
        return self.make_rock(ship_pos)

    def make_rock(self, ship_pos: Vector) -> Rock:
        """Астероид в случайном месте не ближе SPAWN_CLEARANCE к кораблю.

        Направление полёта — случайный угол, величина скорости
        и вращение — случайные числа из диапазонов в настройках.
        """
        while True:
            pos = Vector(self.rng.uniform(0, settings.WIDTH),
                         self.rng.uniform(0, settings.HEIGHT))
            if (pos - ship_pos).length() > settings.SPAWN_CLEARANCE:
                break
        heading = self.rng.uniform(0, 360)
        speed = self.rng.uniform(*settings.ROCK_SPEED)
        size = "small" if self.rng.random() < settings.SMALL_SHARE else "big"
        return Rock(pos, Vector.from_angle(heading, speed),
                    spin=self.rng.uniform(*settings.ROCK_SPIN), size=size,
                    kind=self.rng.randrange(settings.ROCK_KINDS),
                    angle=self.rng.uniform(0, 360))
