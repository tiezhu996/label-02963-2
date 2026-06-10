import unittest
from unittest.mock import patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import Game
from config import ROWS, COLS


class TestReset(unittest.TestCase):
    def setUp(self):
        self.pygame_patcher = patch('game.pygame')
        self.mock_pygame = self.pygame_patcher.start()
        self.mock_pygame.display.set_mode.return_value = MagicMock()
        self.mock_pygame.time.get_ticks.return_value = 1000

        self.renderer_patcher = patch('game.Renderer')
        self.renderer_patcher.start()

        self.game = Game()
        self.mock_rect = MagicMock()
        self.mock_rect.center = (100, 100)
        self.game.board.get_tile_rect = MagicMock(return_value=self.mock_rect)

    def tearDown(self):
        self.pygame_patcher.stop()
        self.renderer_patcher.stop()

    def test_reset_clears_score(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertGreater(self.game.score, 0)

        self.game.reset_game()
        self.assertEqual(self.game.score, 0)

    def test_reset_clears_combo(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertGreater(self.game.combo, 0)

        self.game.reset_game()
        self.assertEqual(self.game.combo, 0)

    def test_reset_clears_selected(self):
        self.game.selected = (0, 0)
        self.game.reset_game()
        self.assertIsNone(self.game.selected)

    def test_reset_clears_particles(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertGreater(len(self.game.particles), 0)

        self.game.reset_game()
        self.assertEqual(self.game.particles, [])

    def test_reset_creates_new_board(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertLess(self.game.board.remaining, ROWS * COLS)

        self.game.reset_game()
        self.assertEqual(self.game.board.remaining, ROWS * COLS)

    def test_reset_clears_last_match_time(self):
        self.mock_pygame.time.get_ticks.return_value = 5000
        self.game.handle_match((0, 0), (0, 1))
        self.assertGreater(self.game.last_match_time, 0)

        self.game.reset_game()
        self.assertEqual(self.game.last_match_time, 0)

    def test_reset_clears_hover_tile(self):
        self.game.hover_tile = (2, 3)
        self.game.reset_game()
        self.assertIsNone(self.game.hover_tile)

    def test_reset_after_partial_play(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.mock_pygame.time.get_ticks.return_value = 1500
        self.game.handle_match((2, 0), (2, 1))
        self.game.selected = (4, 0)
        self.game.hover_tile = (4, 1)

        self.game.reset_game()

        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.combo, 0)
        self.assertIsNone(self.game.selected)
        self.assertEqual(self.game.particles, [])
        self.assertEqual(self.game.board.remaining, ROWS * COLS)
        self.assertEqual(self.game.last_match_time, 0)
        self.assertIsNone(self.game.hover_tile)

    def test_multiple_resets(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.game.reset_game()
        self.assertEqual(self.game.score, 0)

        self.game.board.get_tile_rect = MagicMock(return_value=self.mock_rect)
        self.mock_pygame.time.get_ticks.return_value = 2000
        self.game.handle_match((0, 0), (0, 1))
        self.assertGreater(self.game.score, 0)

        self.game.reset_game()
        self.assertEqual(self.game.score, 0)

    def test_reset_board_has_valid_tiles(self):
        self.game.reset_game()
        for r in range(ROWS):
            for c in range(COLS):
                self.assertGreaterEqual(self.game.board.get_tile(r, c), 0)

    def test_reset_on_fresh_game(self):
        self.game.reset_game()
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.combo, 0)
        self.assertIsNone(self.game.selected)
        self.assertEqual(self.game.particles, [])
        self.assertEqual(self.game.board.remaining, ROWS * COLS)
        self.assertEqual(self.game.last_match_time, 0)
        self.assertIsNone(self.game.hover_tile)

    def test_reset_breaks_combo_chain(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.mock_pygame.time.get_ticks.return_value = 1500
        self.game.handle_match((2, 0), (2, 1))
        self.assertEqual(self.game.combo, 2)

        self.game.reset_game()

        self.assertEqual(self.game.combo, 0)
        self.game.board.get_tile_rect = MagicMock(return_value=self.mock_rect)
        self.mock_pygame.time.get_ticks.return_value = 3000
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.combo, 1)


if __name__ == '__main__':
    unittest.main()
