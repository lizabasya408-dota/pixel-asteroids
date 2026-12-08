"""Сцена: рисует мир игры на холсте."""

from __future__ import annotations

import random
import time
import tkinter as tk

from src import settings
from src.models.world import Mode, World
from src.renderers.layer import Layer
from src.renderers.tiles import TileSheet, picture


class Stage:
    """Рисует небо, фоновые камни, астероиды, ракеты, корабль и взрывы.

    Небо рисуется один раз. Остальное разложено по слоям ``Layer``,
    которые поднимаются по порядку снизу вверх — так корабль всегда
    поверх астероидов, а заставка поверх всего.
    """

    def __init__(self, canvas: tk.Canvas) -> None:
        """Загрузить картинки, нарисовать небо, подготовить слои."""
        self.canvas = canvas
        self.sky = picture("sky.png")
        canvas.create_image(0, 0, image=self.sky, anchor="nw")
        self.title = picture("title.png")
        self.ship = TileSheet("ship.png", settings.SHIP_ANGLES)
        self.ship_fire = TileSheet("ship_thrust.png", settings.SHIP_ANGLES,
                                   settings.FLAME_PHASES)
        self.missile = TileSheet("missile.png", settings.SHIP_ANGLES)
        self.rocks = {
            "big": TileSheet("rocks_big.png", settings.ROCK_ANGLES,
                             settings.ROCK_KINDS),
            "small": TileSheet("rocks_small.png", settings.ROCK_ANGLES,
                               settings.ROCK_KINDS),
        }
        self.blast = TileSheet("blast.png", 5, 2)
        # Взрыв маленького астероида — уменьшенный на треть:
        # subsample(3) оставляет каждый третий пиксель, zoom(2) удваивает.
        self.small_blast = [[f.subsample(3).zoom(2) for f in row]
                            for row in self.blast.frames]
        self.drift = TileSheet("drift.png", settings.DRIFT_KINDS)
        # Места фоновых камней: случайные, но одинаковые при каждом
        # запуске, потому что у генератора фиксированное зерно.
        rng = random.Random(8)
        span = settings.WIDTH + 2 * settings.DRIFT_PAD
        self.drift_rocks = [(rng.uniform(0, span),
                             rng.uniform(30, settings.HEIGHT - 30),
                             i % settings.DRIFT_KINDS)
                            for i in range(settings.DRIFT_COUNT)]
        self.layers = [Layer(canvas, name) for name in (
            "drift", "rocks", "missiles", "ship", "blasts", "title")]

    def render(self, world: World) -> None:
        """Нарисовать текущее состояние мира."""
        dx, dy = self._shake_offset(world)
        drift, rocks, missiles, ship, blasts, title = self.layers
        drift.sync(self._drift_sprites(world))
        rocks.sync(
            (rock, rock.pos.x + dx, rock.pos.y + dy,
             self.rocks[rock.size].turned(rock.angle, rock.kind))
            for rock in world.rocks)
        missiles.sync(
            (m, m.pos.x + dx, m.pos.y + dy, self.missile.turned(m.angle))
            for m in world.missiles)
        ship.sync(self._ship_sprites(world, dx, dy))
        blasts.sync(
            (b, b.pos.x + dx, b.pos.y + dy, self._blast_frame(b))
            for b in world.blasts)
        center = world.center
        title.sync([("title", center.x, center.y, self.title)]
                   if world.mode is Mode.TITLE else [])
        for layer in self.layers:
            layer.lift()

    @staticmethod
    def _shake_offset(world: World) -> tuple[float, float]:
        """Сдвиг всей сцены при тряске: случайный, затухает со временем."""
        if world.shake <= 0:
            return 0.0, 0.0
        power = settings.SHAKE_POWER * world.shake / settings.SHAKE_TIME
        return (random.uniform(-power, power), random.uniform(-power, power))

    def _drift_sprites(self, world: World) -> list:
        """Полупрозрачные камни фона: едут влево и появляются справа.

        Лента длиннее экрана на DRIFT_PAD с каждой стороны: камень,
        уехавший за левый край, возвращается справа, но за экраном.
        """
        span = settings.WIDTH + 2 * settings.DRIFT_PAD
        return [(i, (x - world.drift) % span - settings.DRIFT_PAD, y,
                 self.drift.tile(kind))
                for i, (x, y, kind) in enumerate(self.drift_rocks)]

    def _ship_sprites(self, world: World, dx: float, dy: float) -> list:
        """Корабль: без огня или с мерцающим огнём; под защитой мигает."""
        ship = world.ship
        if ship is None:
            return []
        now = time.perf_counter()
        if ship.shield > 0 and int(now * 8) % 2:
            return []
        if ship.engine_on:
            phase = int(now * settings.FLAME_FPS) % settings.FLAME_PHASES
            image = self.ship_fire.turned(ship.angle, phase)
        else:
            image = self.ship.turned(ship.angle)
        return [("ship", ship.pos.x + dx, ship.pos.y + dy, image)]

    def _blast_frame(self, blast) -> tk.PhotoImage:
        """Кадр взрыва: 10 кадров лежат в сетке 5 × 2."""
        col, row = blast.frame % 5, blast.frame // 5
        if blast.small:
            return self.small_blast[row][col]
        return self.blast.tile(col, row)
