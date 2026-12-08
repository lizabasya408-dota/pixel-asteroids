"""Тесты вектора, тел, корабля, ракет и взрывов."""

import math
import os
import tempfile
import unittest

from src import settings
from src.models.blast import Blast
from src.models.body import Body
from src.models.missile import Missile
from src.models.record import RecordFile
from src.models.ship import Ship
from src.models.vector import Vector

DT = settings.STEP


class VectorTest(unittest.TestCase):
    """Арифметика векторов."""

    def test_math(self):
        """Сложение, вычитание, умножение на число, длина."""
        a, b = Vector(3, 4), Vector(1, 2)
        self.assertEqual(a + b, Vector(4, 6))
        self.assertEqual(a - b, Vector(2, 2))
        self.assertEqual(a * 2, Vector(6, 8))
        self.assertEqual(a.length(), 5)

    def test_from_angle(self):
        """0° — вверх, 90° — вправо."""
        up = Vector.from_angle(0)
        right = Vector.from_angle(90, 2)
        self.assertAlmostEqual(up.x, 0)
        self.assertAlmostEqual(up.y, -1)
        self.assertAlmostEqual(right.x, 2)
        self.assertAlmostEqual(right.y, 0)

    def test_with_length(self):
        """Длина меняется, направление нет; у нулевого — ноль."""
        v = Vector(3, 4).with_length(10)
        self.assertAlmostEqual(v.x, 6)
        self.assertAlmostEqual(v.y, 8)
        self.assertEqual(Vector().with_length(5), Vector())

    def test_wrapped(self):
        """Точка за краем переносится на другую сторону."""
        self.assertEqual(Vector(845, -3).wrapped(840, 600), Vector(5, 597))


class BodyTest(unittest.TestCase):
    """Движение по полю без краёв и столкновения."""

    def test_advance_wraps_and_keeps_speed(self):
        """Вылетел справа — появился слева, скорость и вращение те же."""
        body = Body(Vector(835, 100), Vector(1200, 0), spin=60)
        body.advance(0.01, 840, 600)
        self.assertAlmostEqual(body.pos.x, 7)
        self.assertEqual(body.vel, Vector(1200, 0))
        self.assertEqual(body.spin, 60)

    def test_touches(self):
        """Касание — когда расстояние меньше суммы радиусов."""
        a = Body(Vector(0, 0), radius=10)
        self.assertTrue(a.touches(Body(Vector(15, 0), radius=6)))
        self.assertFalse(a.touches(Body(Vector(17, 0), radius=6)))


class ShipTest(unittest.TestCase):
    """Корабль."""

    def test_starts_still_with_shield(self):
        """Новый корабль стоит носом вверх и защищён."""
        ship = Ship(Vector(10, 10))
        self.assertEqual(ship.vel, Vector())
        self.assertEqual(ship.angle, 0)
        self.assertGreater(ship.shield, 0)

    def test_burn_has_top_speed(self):
        """Разгон не быстрее TOP_SPEED, двигатель отмечен включённым."""
        ship = Ship(Vector())
        for _ in range(2000):
            ship.burn(DT)
        self.assertTrue(ship.engine_on)
        self.assertAlmostEqual(ship.vel.length(), settings.TOP_SPEED)

    def test_coast_stops_completely(self):
        """Без двигателя корабль тормозит до полной остановки."""
        ship = Ship(Vector())
        ship.vel = Vector(200, 0)
        seconds = 200 / settings.COAST_DECEL + 0.1
        for _ in range(int(seconds / DT)):
            ship.coast(DT)
        self.assertFalse(ship.engine_on)
        self.assertEqual(ship.vel.length(), 0)

    def test_steer(self):
        """Поворот влево из 0° даёт угол около 360."""
        ship = Ship(Vector())
        ship.steer(-1, 0.5)
        self.assertAlmostEqual(ship.angle, 360 - settings.TURN_RATE * 0.5)

    def test_nose(self):
        """Нос — впереди центра на NOSE пикселей."""
        ship = Ship(Vector(100, 100))
        ship.angle = 90
        nose = ship.nose()
        self.assertAlmostEqual(nose.x, 100 + settings.NOSE)
        self.assertAlmostEqual(nose.y, 100)


class MissileTest(unittest.TestCase):
    """Ракеты."""

    def test_cannot_cross_field(self):
        """Путь ракеты за жизнь меньше меньшей стороны поля."""
        path = settings.MISSILE_SPEED * settings.MISSILE_LIFE
        self.assertLess(path, min(settings.WIDTH, settings.HEIGHT))

    def test_constant_speed_and_expiry(self):
        """Скорость не меняется; через MISSILE_LIFE ракета исчезает."""
        missile = Missile(Vector(400, 300), 45)
        self.assertAlmostEqual(missile.vel.length(), settings.MISSILE_SPEED)
        steps = math.ceil(settings.MISSILE_LIFE / DT) + 1
        for _ in range(steps):
            missile.advance(DT, 840, 600)
            self.assertAlmostEqual(missile.vel.length(),
                                   settings.MISSILE_SPEED)
        self.assertTrue(missile.expired)


class BlastTest(unittest.TestCase):
    """Анимация взрыва."""

    def test_frames_go_one_by_one(self):
        """Кадр растёт по BLAST_FPS в секунду, потом взрыв закончен."""
        blast = Blast(Vector())
        blast.update(1 / settings.BLAST_FPS * 3.5)
        self.assertEqual(blast.frame, 3)
        blast.update(1.0)
        self.assertTrue(blast.finished)


class RecordTest(unittest.TestCase):
    """Сохранение рекорда в файл."""

    def test_save_and_load(self):
        """Нет файла — 0; сохраняется только больший рекорд."""
        with tempfile.TemporaryDirectory() as folder:
            record = RecordFile(os.path.join(folder, "best.txt"))
            self.assertEqual(record.load(), 0)
            record.save(7)
            record.save(3)
            self.assertEqual(record.load(), 7)


if __name__ == "__main__":
    unittest.main()
