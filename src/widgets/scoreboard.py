"""Табло: очки и рекорд пиксельными цифрами, жизни сердечками."""

from __future__ import annotations

import tkinter as tk

from src import settings
from src.models.world import Mode, World
from src.renderers.layer import Layer
from src.renderers.tiles import TileSheet, picture

DIGIT_WIDTH = 6 * settings.SCALE        # ширина цифры на экране
HEART_WIDTH = 10 * settings.SCALE       # ширина сердечка на экране


class Scoreboard:
    """Рисует табло поверх игры.

    Цифры и сердечки — тоже тайловые листы: ``digits.png`` —
    10 кадров «0»…«9», ``hearts.png`` — полное и пустое сердце.
    Табло видно всегда, в том числе на заставке после конца игры.
    """

    def __init__(self, canvas: tk.Canvas) -> None:
        """Загрузить картинки табло и поставить подписи."""
        self.canvas = canvas
        self.digits = TileSheet("digits.png", 10)
        self.hearts = TileSheet("hearts.png", 2)
        self.labels = [picture("label_score.png"),
                       picture("label_best.png")]
        self.pause_image = picture("label_pause.png")
        canvas.create_image(16, 14, image=self.labels[0], anchor="nw",
                            tags="board")
        canvas.create_image(16, 66, image=self.labels[1], anchor="nw",
                            tags="board")
        self.numbers = Layer(canvas, "board-numbers")
        self.life_layer = Layer(canvas, "board-lives")
        self.pause = Layer(canvas, "board-pause")

    def render(self, world: World) -> None:
        """Обновить очки, рекорд, жизни и надпись паузы."""
        sprites = self._number("score", world.score, 132, 28)
        sprites += self._number("best", world.best, 168, 81)
        self.numbers.sync(sprites)
        self.life_layer.sync(self._hearts(world.lives))
        center = world.center
        self.pause.sync([("pause", center.x, center.y, self.pause_image)]
                        if world.mode is Mode.PAUSE else [])
        for tag in ("board", "board-numbers", "board-lives", "board-pause"):
            self.canvas.tag_raise(tag)

    def _number(self, name: str, value: int, x: float, y: float) -> list:
        """Число из картинок-цифр: каждую цифру ставим правее предыдущей.

        ``str(value)`` даёт строку цифр, например "27", а ``int(ch)`` —
        номер кадра в листе цифр.
        """
        return [((name, i), x + i * DIGIT_WIDTH, y,
                 self.digits.tile(int(ch)))
                for i, ch in enumerate(str(value))]

    def _hearts(self, lives: int) -> list:
        """Сердечки справа вверху: полных столько, сколько жизней.

        Сердечек всегда не меньше трёх, лишние — пустые. Если жизней 0,
        все сердечки пустые, но корабль ещё летает: игра закончится,
        только если он разобьётся при нуле жизней.
        """
        count = max(settings.START_LIVES, lives)
        right = settings.WIDTH - 24
        return [(("heart", i), right - (count - 1 - i) * (HEART_WIDTH + 6),
                 30, self.hearts.tile(0 if i < lives else 1))
                for i in range(count)]
