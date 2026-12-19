"""Run with python -m unittest -v. No display is needed."""
import unittest
import pygame as pg
from game import Game, H, W, View


class GameTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.game.key(pg.K_RETURN)

    def test_movement_pause_and_limits(self):
        g = self.game
        for _ in range(100):
            g.update(1/60, pg.Vector2(-1, 1), False)
        self.assertEqual(g.ship, pg.Vector2(24, H-36))
        g.key(pg.K_p)
        g.update(0.02, pg.Vector2(1, 0), True)
        self.assertEqual(g.ship.x, 24)
        self.assertFalse(g.shots)
        g.key(pg.K_p)
        self.assertEqual(g.state, "playing")

    def test_shoot_and_score(self):
        g = self.game
        g.enemies.append(g.ship + (0, -90))
        for _ in range(6):
            g.update(1/60, pg.Vector2(), True)
        self.assertEqual(g.score, 10)
        self.assertFalse(g.shots or g.enemies)
        self.assertEqual(g.lives, 3)

    def test_lives_shield_end_restart(self):
        g = self.game
        for i in range(3):
            g.shield = 0
            g.enemies = [g.ship.copy(), pg.Vector2(60, H+20)]
            g.update(1/60, pg.Vector2(), False)
            self.assertEqual(g.lives, 2-i)
        self.assertEqual(g.state, "over")
        g.key(pg.K_RETURN)
        self.assertEqual((g.state, g.lives, g.score), ("playing", 3, 0))

    def test_missed_enemy(self):
        self.game.enemies.append(pg.Vector2(30, H+20))
        self.game.update(1/60, pg.Vector2(), False)
        self.assertEqual(self.game.lives, 2)

    def test_render_all_screens(self):
        pg.font.init()
        view = View(pg.Surface((W, H)))
        for state in ("ready", "playing", "paused", "over"):
            self.game.state = state
            view.draw(self.game, 0)


if __name__ == "__main__":
    unittest.main()
