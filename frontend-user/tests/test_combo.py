import unittest
import sys
import os

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
pygame.init()
pygame.display.set_mode((1, 1))

from game import Game
from config import ROWS, COLS, COMBO_TIME_WINDOW


class TestCombo(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        for r in range(ROWS):
            for c in range(COLS):
                self.game.board.set_tile(r, c, -1)
        self.game.score = 0
        self.game.combo = 0
        self.game.last_match_time = 0
        self._original_get_ticks = pygame.time.get_ticks

    def tearDown(self):
        pygame.time.get_ticks = self._original_get_ticks

    def _set_time(self, value):
        pygame.time.get_ticks = lambda: value

    def test_first_match_sets_combo_to_one(self):
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self._set_time(500)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.combo, 1)

    def test_combo_increments_within_time_window(self):
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self.game.board.set_tile(1, 0, 1)
        self.game.board.set_tile(1, 1, 1)
        self.game.board.set_tile(2, 0, 2)
        self.game.board.set_tile(2, 1, 2)

        self._set_time(1000)
        self.game.handle_match((0, 0), (0, 1))
        self._set_time(1500)
        self.game.handle_match((1, 0), (1, 1))
        self._set_time(2000)
        self.game.handle_match((2, 0), (2, 1))

        self.assertEqual(self.game.combo, 3)

    def test_combo_resets_after_time_window(self):
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self.game.board.set_tile(1, 0, 1)
        self.game.board.set_tile(1, 1, 1)

        self._set_time(1000)
        self.game.handle_match((0, 0), (0, 1))
        self._set_time(1000 + COMBO_TIME_WINDOW + 1)
        self.game.handle_match((1, 0), (1, 1))

        self.assertEqual(self.game.combo, 1)

    def test_combo_at_exact_window_boundary_resets(self):
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self.game.board.set_tile(1, 0, 1)
        self.game.board.set_tile(1, 1, 1)

        self._set_time(1000)
        self.game.handle_match((0, 0), (0, 1))
        self._set_time(1000 + COMBO_TIME_WINDOW)
        self.game.handle_match((1, 0), (1, 1))

        self.assertEqual(self.game.combo, 1)

    def test_last_match_time_updates_each_match(self):
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)

        self._set_time(4242)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.last_match_time, 4242)


if __name__ == '__main__':
    unittest.main()
