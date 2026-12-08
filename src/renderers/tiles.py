"""Загрузка пиксельных картинок и нарезка тайловых листов."""

from __future__ import annotations

import os
import tkinter as tk

from src import settings

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "assets")


def picture(name: str) -> tk.PhotoImage:
    """Загрузить картинку и увеличить её в SCALE раз.

    Картинки нарисованы маленькими, и ``zoom`` превращает каждый
    пиксель в квадрат SCALE × SCALE — так получается пиксель-арт.
    """
    small = tk.PhotoImage(file=os.path.join(ASSETS, name))
    return small.zoom(settings.SCALE, settings.SCALE)


class TileSheet:
    """Тайловый лист: картинка-сетка из одинаковых кадров.

    Сетка ``rows`` × ``cols``: например, у ``ship_thrust.png``
    по горизонтали 36 углов поворота, а по вертикали 2 фазы мерцания
    пламени. Кадр берётся по номеру строки и столбца.
    """

    def __init__(self, name: str, cols: int, rows: int = 1) -> None:
        """Загрузить лист ``name`` и разрезать его на кадры."""
        sheet = tk.PhotoImage(file=os.path.join(ASSETS, name))
        self.cols = cols
        self.rows = rows
        w = sheet.width() // cols
        h = sheet.height() // rows
        self.frames: list[list[tk.PhotoImage]] = []
        for row in range(rows):
            line = []
            for col in range(cols):
                tile = tk.PhotoImage()
                # Команда Tk «copy» вырезает прямоугольник кадра из листа
                # и сразу увеличивает его в SCALE раз (-zoom).
                tile.tk.call(tile, "copy", sheet,
                             "-from", col * w, row * h,
                             (col + 1) * w, (row + 1) * h,
                             "-zoom", settings.SCALE, settings.SCALE)
                line.append(tile)
            self.frames.append(line)

    def tile(self, col: int, row: int = 0) -> tk.PhotoImage:
        """Кадр в столбце ``col`` и строке ``row``."""
        return self.frames[row % self.rows][col % self.cols]

    def turned(self, angle: float, row: int = 0) -> tk.PhotoImage:
        """Кадр, повёрнутый ближе всего к углу ``angle``.

        На один столбец приходится 360 / cols градусов. Делим угол
        на этот шаг и округляем — получаем номер столбца.
        """
        step = 360 / self.cols
        return self.tile(round(angle / step), row)
