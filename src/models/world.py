"""Мир игры: режимы, корабль, астероиды, ракеты, очки и жизни."""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum

from src import settings
from src.models.blast import Blast
from src.models.missile import Missile
from src.models.rock import Rock
from src.models.ship import Ship
from src.models.spawner import Spawner
from src.models.vector import Vector


class Mode(Enum):
    """Режим игры."""

    TITLE = "заставка"      # в начале и после конца игры
    PLAY = "игра"
    PAUSE = "пауза"


@dataclass
class Keys:
    """Какие клавиши сейчас зажаты."""

    left: bool = False
    right: bool = False
    up: bool = False
    fire: bool = False


class World:
    """Всё, что происходит в игре, без окна и картинок.

    Каждый шаг ``tick`` двигает объекты и проверяет столкновения.
    Счёт и жизни хранятся здесь и остаются после конца игры, чтобы
    их было видно на заставке.
    """

    def __init__(self, rng: random.Random | None = None,
                 best: int = 0) -> None:
        """Мир на заставке: 0 очков, 3 жизни, корабля и астероидов нет."""
        self.width = settings.WIDTH
        self.height = settings.HEIGHT
        self.mode = Mode.TITLE
        self.score = 0
        self.best = best
        self.lives = settings.START_LIVES
        self.ship: Ship | None = None
        self.rocks: list[Rock] = []
        self.missiles: list[Missile] = []
        self.blasts: list[Blast] = []
        self.spawner = Spawner(rng or random.Random())
        self.drift = 0.0        # насколько уехал влево фоновый слой
        self.shake = 0.0        # сколько ещё трясти экран, секунд

    @property
    def center(self) -> Vector:
        """Центр поля."""
        return Vector(self.width / 2, self.height / 2)

    # ----------------------------------------------------------------------
    # Заставка, начало игры, пауза
    # ----------------------------------------------------------------------
    def title_box(self) -> tuple[float, float, float, float]:
        """Границы заставки (лево, верх, право, низ) — она по центру поля."""
        left = (self.width - settings.TITLE_WIDTH) / 2
        top = (self.height - settings.TITLE_HEIGHT) / 2
        return (left, top, left + settings.TITLE_WIDTH,
                top + settings.TITLE_HEIGHT)

    def click(self, x: float, y: float) -> bool:
        """Щелчок мышью. Игра начинается, только если попали по заставке.

        Возвращает True, если игра началась. Щелчки мимо заставки
        и щелчки во время игры ничего не делают.
        """
        left, top, right, bottom = self.title_box()
        on_title = left <= x <= right and top <= y <= bottom
        if self.mode is Mode.TITLE and on_title:
            self.start()
            return True
        return False

    def start(self) -> None:
        """Новая игра: 0 очков, 3 жизни, пустое поле, корабль в центре."""
        self.score = 0
        self.lives = settings.START_LIVES
        self.rocks.clear()
        self.missiles.clear()
        self.blasts.clear()
        self.spawner.reset()
        self.ship = Ship(self.center)
        self.mode = Mode.PLAY

    def toggle_pause(self) -> None:
        """Пауза ↔ игра. На заставке ничего не делает."""
        if self.mode is Mode.PLAY:
            self.mode = Mode.PAUSE
        elif self.mode is Mode.PAUSE:
            self.mode = Mode.PLAY

    # ----------------------------------------------------------------------
    # Один шаг мира
    # ----------------------------------------------------------------------
    def tick(self, dt: float, keys: Keys) -> None:
        """Прожить ``dt`` секунд с зажатыми клавишами ``keys``."""
        if self.mode is Mode.PAUSE:
            return
        # Фоновый слой едет влево всегда, и на заставке тоже.
        self.drift += settings.DRIFT_SPEED * dt
        self.shake = max(0.0, self.shake - dt)
        for blast in self.blasts:
            blast.update(dt)
        self.blasts = [b for b in self.blasts if not b.finished]
        if self.mode is not Mode.PLAY:
            return

        self._fly_ship(dt, keys)
        for missile in self.missiles:
            missile.advance(dt, self.width, self.height)
        self.missiles = [m for m in self.missiles if not m.expired]
        for rock in self.rocks:
            rock.advance(dt, self.width, self.height)
        new_rock = self.spawner.update(dt, self.score, len(self.rocks),
                                       self.ship.pos)
        if new_rock:
            self.rocks.append(new_rock)
        self._hit_rocks()
        self._check_crash()

    def _fly_ship(self, dt: float, keys: Keys) -> None:
        """Повернуть корабль, включить или выключить двигатель, стрелять."""
        ship = self.ship
        if keys.left:
            ship.steer(-1, dt)
        if keys.right:
            ship.steer(+1, dt)
        if keys.up:
            ship.burn(dt)
        else:
            ship.coast(dt)
        ship.advance(dt, self.width, self.height)
        ship.count_down(dt)
        if keys.fire and ship.reload == 0:
            self.shoot()

    def shoot(self) -> Missile:
        """Выпустить ракету из носа туда, куда смотрит корабль."""
        missile = Missile(self.ship.nose(), self.ship.angle)
        self.missiles.append(missile)
        self.ship.reload = settings.RELOAD
        return missile

    # ----------------------------------------------------------------------
    # Столкновения
    # ----------------------------------------------------------------------
    def _blow_up(self, rock: Rock) -> None:
        """Убрать астероид, на его месте — анимация взрыва."""
        self.rocks.remove(rock)
        self.blasts.append(Blast(rock.pos, small=rock.size == "small"))

    def _hit_rocks(self) -> None:
        """Ракета попала в астероид: исчезают оба, взрыв, +1 очко."""
        for missile in list(self.missiles):
            target = next((r for r in self.rocks if missile.touches(r)),
                          None)
            if target is None:
                continue
            self.missiles.remove(missile)
            self._blow_up(target)
            self.score += settings.POINTS_PER_ROCK
            self.best = max(self.best, self.score)

    def _check_crash(self) -> None:
        """Корабль врезался в астероид.

        Астероид взрывается, экран трясётся. Если в этот момент жизней
        уже 0 — игра окончена. Иначе жизней на одну меньше, и новый
        неподвижный корабль появляется в центре.
        """
        if self.ship.shield > 0:
            return
        rock = next((r for r in self.rocks if self.ship.touches(r)), None)
        if rock is None:
            return
        self._blow_up(rock)
        self.shake = settings.SHAKE_TIME
        if self.lives == 0:
            self.game_over()
        else:
            self.lives -= 1
            self.ship = Ship(self.center)

    def game_over(self) -> None:
        """Снова заставка. Корабль, астероиды и ракеты исчезают.

        Очки и жизни не сбрасываются — они остаются на экране.
        """
        self.mode = Mode.TITLE
        self.ship = None
        self.rocks.clear()
        self.missiles.clear()
