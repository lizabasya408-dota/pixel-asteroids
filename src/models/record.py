"""Рекорд, который сохраняется в файл между запусками игры."""

from __future__ import annotations

import os


class RecordFile:
    """Читает и записывает лучший счёт в текстовый файл.

    Если файла ещё нет или в нём ерунда, рекорд считается равным 0.
    """

    def __init__(self, path: str) -> None:
        """Запомнить путь к файлу."""
        self.path = path

    def load(self) -> int:
        """Прочитать рекорд из файла."""
        try:
            with open(self.path, encoding="utf-8") as file:
                return max(0, int(file.read().strip()))
        except (OSError, ValueError):
            return 0

    def save(self, best: int) -> None:
        """Записать рекорд, если он больше сохранённого."""
        if best <= self.load():
            return
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as file:
            file.write(str(best))
