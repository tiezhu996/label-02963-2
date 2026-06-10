import unittest
import sys
import os

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
pygame.init()
pygame.display.set_mode((1, 1))

from game import Game
from config import ROWS, COLS, TILE_THEMES, COMBO_TIME_WINDOW


class TestScore(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        for r in range(ROWS):
            for c in range(COLS):
                self.game.board.set_tile(r, c, -1)
        self.game.score = 0
        self.game.combo = 0
        self.game.last_match_time = 0

    def test_initial_score_is_zero(self):
        self.assertEqual(self.game.score, 0)

    def test_first_match_awards_ten_points(self):
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 10)

    def test_consecutive_matches_apply_combo_multiplier(self):
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self.game.board.set_tile(1, 0, 1)
        self.game.board.set_tile(1, 1, 1)

        original_get_ticks = pygame.time.get_ticks
        pygame.time.get_ticks = lambda: 1000
        try:
            self.game.handle_match((0, 0), (0, 1))
            pygame.time.get_ticks = lambda: 1000 + COMBO_TIME_WINDOW // 2
            self.game.handle_match((1, 0), (1, 1))
        finally:
            pygame.time.get_ticks = original_get_ticks

        self.assertEqual(self.game.score, 10 + 20)

    def test_score_resets_combo_after_timeout(self):
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self.game.board.set_tile(1, 0, 1)
        self.game.board.set_tile(1, 1, 1)

        original_get_ticks = pygame.time.get_ticks
        pygame.time.get_ticks = lambda: 1000
        try:
            self.game.handle_match((0, 0), (0, 1))
            pygame.time.get_ticks = lambda: 1000 + COMBO_TIME_WINDOW + 1
            self.game.handle_match((1, 0), (1, 1))
        finally:
            pygame.time.get_ticks = original_get_ticks

        self.assertEqual(self.game.score, 10 + 10)

    def test_invalid_tile_type_does_not_change_score(self):
        self.game.board.set_tile(0, 0, len(TILE_THEMES))
        self.game.board.set_tile(0, 1, len(TILE_THEMES))
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 0)

    def test_negative_tile_type_does_not_change_score(self):
        self.game.board.set_tile(0, 0, -1)
        self.game.board.set_tile(0, 1, -1)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 0)


if __name__ == '__main__':
    unittest.main()
