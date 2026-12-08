"""Тесты правил игры (класс World)."""

import random
import unittest

from src import settings
from src.models.missile import Missile
from src.models.rock import Rock
from src.models.vector import Vector
from src.models.world import Keys, Mode, World

DT = settings.STEP


def still_rock(x, y, size="big"):
    """Неподвижный астероид в точке (x, y)."""
    return Rock(Vector(x, y), Vector(), spin=0, size=size, kind=0)


class WorldTest(unittest.TestCase):
    """Правила игры."""

    def setUp(self):
        """Мир с предсказуемой «случайностью»."""
        self.world = World(random.Random(3))

    def play(self):
        """Начать игру и убрать защиту корабля."""
        self.world.start()
        self.world.ship.shield = 0
        self.world.spawner.timer = 1000     # новые камни не мешают

    def test_title_screen(self):
        """На заставке 3 жизни, 0 очков, корабля нет."""
        self.assertIs(self.world.mode, Mode.TITLE)
        self.assertEqual((self.world.lives, self.world.score), (3, 0))
        self.assertIsNone(self.world.ship)

    def test_click_outside_title_ignored(self):
        """Щелчок мимо заставки игру не начинает."""
        self.assertFalse(self.world.click(10, 10))
        self.assertIs(self.world.mode, Mode.TITLE)

    def test_click_on_title_starts(self):
        """Щелчок по заставке: игра, корабль в центре."""
        left, top, _, _ = self.world.title_box()
        self.assertTrue(self.world.click(left + 1, top + 1))
        self.assertIs(self.world.mode, Mode.PLAY)
        self.assertEqual(self.world.ship.pos, self.world.center)

    def test_drift_moves_on_title(self):
        """Фоновый слой движется уже на заставке."""
        self.world.tick(1.0, Keys())
        self.assertAlmostEqual(self.world.drift, settings.DRIFT_SPEED)

    def test_rocks_appear_away_from_ship(self):
        """Астероиды появляются со временем и не рядом с кораблём."""
        self.world.start()
        self.world.ship.shield = 1000
        for _ in range(int(6 / DT)):
            self.world.tick(DT, Keys())
        self.assertGreater(len(self.world.rocks), 2)
        rock = self.world.spawner.make_rock(self.world.ship.pos)
        distance = (rock.pos - self.world.ship.pos).length()
        self.assertGreater(distance, settings.SPAWN_CLEARANCE)

    def test_engine_flag_follows_up_key(self):
        """Стрелка вверх включает двигатель, отпустил — выключен."""
        self.play()
        self.world.tick(DT, Keys(up=True))
        self.assertTrue(self.world.ship.engine_on)
        self.world.tick(DT, Keys())
        self.assertFalse(self.world.ship.engine_on)

    def test_fire_from_nose(self):
        """Ракета вылетает из носа корабля в его направлении."""
        self.play()
        self.world.tick(DT, Keys(fire=True))
        missile = self.world.missiles[0]
        self.assertEqual(missile.angle, self.world.ship.angle)
        self.assertLess(missile.pos.y, self.world.ship.pos.y)

    def test_missile_hits_rock(self):
        """Попадание: ракета и астероид исчезают, взрыв, +1 очко."""
        self.play()
        self.world.rocks.append(still_rock(100, 100))
        self.world.missiles.append(Missile(Vector(100, 100), 0))
        self.world.tick(DT, Keys())
        self.assertEqual(self.world.score, 1)
        self.assertEqual(self.world.best, 1)
        self.assertEqual((self.world.rocks, self.world.missiles), ([], []))
        self.assertEqual(len(self.world.blasts), 1)

    def test_crash_costs_life(self):
        """Крушение: жизнь −1, новый неподвижный корабль в центре."""
        self.play()
        self.world.ship.pos = Vector(100, 100)
        self.world.ship.vel = Vector(50, 0)
        self.world.rocks.append(still_rock(100, 100))
        self.world.tick(DT, Keys())
        self.assertEqual(self.world.lives, 2)
        self.assertEqual(self.world.ship.pos, self.world.center)
        self.assertEqual(self.world.ship.vel, Vector())
        self.assertEqual(self.world.rocks, [])
        self.assertGreater(self.world.shake, 0)

    def test_game_over_only_at_zero_lives(self):
        """Конец игры — если жизней было 0 в момент крушения."""
        self.play()
        self.world.score = 5
        self.world.lives = 0
        center = self.world.center
        self.world.rocks.append(still_rock(center.x, center.y))
        self.world.tick(DT, Keys())
        self.assertIs(self.world.mode, Mode.TITLE)
        self.assertIsNone(self.world.ship)
        self.assertEqual((self.world.rocks, self.world.missiles), ([], []))
        self.assertEqual((self.world.score, self.world.lives), (5, 0))

    def test_rocks_fly_through_each_other(self):
        """Астероиды друг с другом не сталкиваются."""
        self.play()
        self.world.ship.pos = Vector(700, 500)
        self.world.rocks += [still_rock(200, 200), still_rock(210, 200)]
        self.world.tick(DT, Keys())
        self.assertEqual(len(self.world.rocks), 2)

    def test_pause_freezes_everything(self):
        """На паузе ничего не движется."""
        self.play()
        self.world.toggle_pause()
        drift = self.world.drift
        self.world.tick(1.0, Keys(up=True))
        self.assertEqual(self.world.drift, drift)
        self.assertEqual(self.world.ship.vel, Vector())
        self.world.toggle_pause()
        self.assertIs(self.world.mode, Mode.PLAY)


if __name__ == "__main__":
    unittest.main()
