import unittest
import sys
import os

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
pygame.init()
pygame.display.set_mode((1, 1))

from game import Game
from particle import Particle
from config import ROWS, COLS


class TestReset(unittest.TestCase):
    def setUp(self):
        self.game = Game()

    def test_reset_clears_score(self):
        self.game.score = 9999
        self.game.reset_game()
        self.assertEqual(self.game.score, 0)

    def test_reset_clears_combo(self):
        self.game.combo = 7
        self.game.reset_game()
        self.assertEqual(self.game.combo, 0)

    def test_reset_clears_last_match_time(self):
        self.game.last_match_time = 12345
        self.game.reset_game()
        self.assertEqual(self.game.last_match_time, 0)

    def test_reset_clears_selected(self):
        self.game.selected = (1, 2)
        self.game.reset_game()
        self.assertIsNone(self.game.selected)

    def test_reset_clears_hover_tile(self):
        self.game.hover_tile = (3, 4)
        self.game.reset_game()
        self.assertIsNone(self.game.hover_tile)

    def test_reset_clears_particles(self):
        self.game.particles = [Particle(0, 0, (255, 255, 255)) for _ in range(5)]
        self.game.reset_game()
        self.assertEqual(self.game.particles, [])

    def test_reset_creates_fresh_board(self):
        previous_board = self.game.board
        self.game.board.set_tile(0, 0, -1)
        self.game.board.set_tile(0, 1, -1)
        self.game.board.remaining = 0
        self.game.reset_game()
        self.assertIsNot(self.game.board, previous_board)
        self.assertEqual(self.game.board.remaining, ROWS * COLS)

    def test_reset_after_partial_play_restores_full_state(self):
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self.game.handle_match((0, 0), (0, 1))
        self.assertNotEqual(self.game.score, 0)

        self.game.reset_game()

        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.combo, 0)
        self.assertEqual(self.game.last_match_time, 0)
        self.assertIsNone(self.game.selected)
        self.assertEqual(self.game.particles, [])
        self.assertEqual(self.game.board.remaining, ROWS * COLS)


if __name__ == '__main__':
    unittest.main()
