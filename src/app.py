"""Окно игры: клавиатура, мышь и главный цикл."""

from __future__ import annotations

import os
import time
import tkinter as tk

from src import settings
from src.models.record import RecordFile
from src.models.world import Keys, Mode, World
from src.renderers.stage import Stage
from src.widgets.scoreboard import Scoreboard

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class PixelAsteroids:
    """Приложение: окно, холст, мир игры, сцена и табло.

    Главный цикл устроен с **фиксированным шагом физики**: сколько бы
    времени ни прошло между перерисовками, мир всегда считается шагами
    ровно по 1/120 секунды. Поэтому движение получается ровным
    и одинаковым на любом компьютере.
    """

    def __init__(self) -> None:
        """Создать окно и всё, что в нём, подписаться на события."""
        self.root = tk.Tk()
        self.root.title("Пиксельные астероиды")
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(self.root, width=settings.WIDTH,
                                height=settings.HEIGHT, bg="#1a1033",
                                highlightthickness=0)
        self.canvas.pack()
        self.record = RecordFile(os.path.join(ROOT, settings.BEST_FILE))
        self.world = World(best=self.record.load())
        self.stage = Stage(self.canvas)
        self.board = Scoreboard(self.canvas)
        self.held: set[str] = set()      # названия зажатых клавиш

        self.root.bind("<KeyPress>", self.on_press)
        self.root.bind("<KeyRelease>", self.on_release)
        self.root.bind("<FocusOut>", lambda event: self.held.clear())
        self.canvas.bind("<Button-1>", self.on_click)

        self.last = time.perf_counter()
        self.lag = 0.0

    def keys(self) -> Keys:
        """Перевести зажатые клавиши в команды для мира игры.

        ``keysym`` — название клавиши, оно не зависит от раскладки.
        """
        return Keys(left="Left" in self.held, right="Right" in self.held,
                    up="Up" in self.held, fire="space" in self.held)

    def on_press(self, event: tk.Event) -> None:
        """Клавиша нажата: запомнить её. Esc — пауза."""
        if event.keysym == "Escape":
            self.world.toggle_pause()
        else:
            self.held.add(event.keysym)

    def on_release(self, event: tk.Event) -> None:
        """Клавиша отпущена: забыть её."""
        self.held.discard(event.keysym)

    def on_click(self, event: tk.Event) -> None:
        """Щелчок мышью — мир сам проверит, попали ли по заставке."""
        self.world.click(event.x, event.y)

    def loop(self) -> None:
        """Один оборот главного цикла.

        1. Узнаём, сколько реального времени прошло, и добавляем его
           к «долгу» ``lag``.
        2. Пока долг не меньше одного шага, делаем шаг физики STEP
           и уменьшаем долг. За кадр бывает 1–3 шага.
        3. Рисуем результат и планируем следующий оборот.
        """
        now = time.perf_counter()
        self.lag += min(now - self.last, settings.MAX_LAG)
        self.last = now
        was_playing = self.world.mode is not Mode.TITLE
        keys = self.keys()
        while self.lag >= settings.STEP:
            self.world.tick(settings.STEP, keys)
            self.lag -= settings.STEP
        if was_playing and self.world.mode is Mode.TITLE:
            self.record.save(self.world.best)    # игра только что кончилась
        self.stage.render(self.world)
        self.board.render(self.world)
        self.root.after(settings.FRAME_MS, self.loop)

    def run(self) -> None:
        """Запустить цикл и окно."""
        self.loop()
        self.root.mainloop()
