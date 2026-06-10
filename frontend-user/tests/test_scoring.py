import unittest
import sys
import os
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestScoring(unittest.TestCase):
    def setUp(self):
        self.display_patcher = patch('pygame.display')
        self.mock_display = self.display_patcher.start()
        self.mock_display.set_mode.return_value = MagicMock()

        self.time_patcher = patch('pygame.time')
        self.mock_time = self.time_patcher.start()
        self.mock_time.Clock.return_value = MagicMock()
        self.mock_time.get_ticks.return_value = 0

        self.mouse_patcher = patch('pygame.mouse')
        self.mock_mouse = self.mouse_patcher.start()
        self.mock_mouse.get_pos.return_value = (0, 0)

        self.renderer_patcher = patch('game.Renderer')
        self.mock_renderer_cls = self.renderer_patcher.start()

        self.particle_patcher = patch('game.Particle')
        self.mock_particle_cls = self.particle_patcher.start()

        from game import Game
        self.game = Game()

        for r in range(6):
            for c in range(8):
                self.game.board.set_tile(r, c, -1)

    def tearDown(self):
        self.display_patcher.stop()
        self.time_patcher.stop()
        self.mouse_patcher.stop()
        self.renderer_patcher.stop()
        self.particle_patcher.stop()

    def test_single_match_score(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 10)

    def test_score_starts_at_zero(self):
        self.assertEqual(self.game.score, 0)

    def test_two_separate_matches_score(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.game.board.set_tile(1, 0, 2)
        self.game.board.set_tile(1, 1, 2)

        self.mock_time.get_ticks.return_value = 0
        self.game.handle_match((0, 0), (0, 1))
        first_score = self.game.score

        self.mock_time.get_ticks.return_value = 3000
        self.game.handle_match((1, 0), (1, 1))

        self.assertEqual(self.game.score, first_score + 10)

    def test_combo_multiplies_score(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.game.board.set_tile(0, 2, 2)
        self.game.board.set_tile(0, 3, 2)

        self.mock_time.get_ticks.return_value = 0
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 10)

        self.mock_time.get_ticks.return_value = 500
        self.game.handle_match((0, 2), (0, 3))
        self.assertEqual(self.game.score, 10 + 20)

    def test_triple_combo_score(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.game.board.set_tile(0, 2, 2)
        self.game.board.set_tile(0, 3, 2)
        self.game.board.set_tile(0, 4, 3)
        self.game.board.set_tile(0, 5, 3)

        self.mock_time.get_ticks.return_value = 0
        self.game.handle_match((0, 0), (0, 1))

        self.mock_time.get_ticks.return_value = 500
        self.game.handle_match((0, 2), (0, 3))

        self.mock_time.get_ticks.return_value = 1000
        self.game.handle_match((0, 4), (0, 5))

        self.assertEqual(self.game.score, 10 + 20 + 30)

    def test_reset_game_clears_score(self):
        self.game.score = 1000
        self.game.reset_game()
        self.assertEqual(self.game.score, 0)

    def test_invalid_tile_type_no_score(self):
        from config import TILE_THEMES
        invalid_type = len(TILE_THEMES) + 10

        self.game.board.set_tile(0, 0, invalid_type)
        self.game.board.set_tile(0, 1, invalid_type)
        initial_score = self.game.score

        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, initial_score)

    def test_empty_tiles_no_score(self):
        self.game.board.set_tile(0, 0, -1)
        self.game.board.set_tile(0, 1, -1)
        initial_score = self.game.score

        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, initial_score)

    def test_score_is_non_negative(self):
        self.assertGreaterEqual(self.game.score, 0)

    def test_multiple_combos_accumulate(self):
        for i in range(10):
            r = i // 4
            c1 = (i % 4) * 2
            c2 = c1 + 1
            self.game.board.set_tile(r, c1, i % 8)
            self.game.board.set_tile(r, c2, i % 8)

        for i in range(10):
            r = i // 4
            c1 = (i % 4) * 2
            c2 = c1 + 1
            self.mock_time.get_ticks.return_value = i * 100
            self.game.handle_match((r, c1), (r, c2))

        expected = sum(10 * (i + 1) for i in range(10))
        self.assertEqual(self.game.score, expected)


if __name__ == '__main__':
    unittest.main()
