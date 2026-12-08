"""Слой картинок на холсте, который обновляется каждый кадр."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Hashable, Iterable

Sprite = tuple[Hashable, float, float, tk.PhotoImage]


class Layer:
    """Набор картинок одного вида (например, все астероиды).

    Каждый кадр слою передают список «что и где должно быть»
    (метод ``sync``). Слой сам решает, что сделать на холсте:
    у новых объектов создаёт картинку, у старых только сдвигает её,
    а картинки исчезнувших объектов удаляет. Стирать и создавать
    всё заново каждый кадр было бы намного медленнее.
    """

    def __init__(self, canvas: tk.Canvas, tag: str) -> None:
        """Пустой слой с тегом ``tag``."""
        self.canvas = canvas
        self.tag = tag
        self.items: dict[Hashable, tuple[int, tk.PhotoImage]] = {}

    def sync(self, sprites: Iterable[Sprite]) -> None:
        """Привести холст к списку ``sprites``: (ключ, x, y, картинка)."""
        old = self.items
        self.items = {}
        for key, x, y, image in sprites:
            if key in old:
                item, shown = old.pop(key)
                self.canvas.coords(item, x, y)
                if shown is not image:
                    self.canvas.itemconfigure(item, image=image)
            else:
                item = self.canvas.create_image(x, y, image=image,
                                                tags=self.tag)
            self.items[key] = (item, image)
        for item, _ in old.values():      # этих объектов больше нет
            self.canvas.delete(item)

    def lift(self) -> None:
        """Поднять слой поверх всех, что были подняты раньше."""
        self.canvas.tag_raise(self.tag)
