import unittest
from unittest.mock import patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import Game
from config import COMBO_TIME_WINDOW, TILE_THEMES


class TestScoring(unittest.TestCase):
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

    def test_first_match_base_score(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 10)

    def test_first_match_combo_is_one(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.combo, 1)

    def test_combo_within_time_window(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.mock_pygame.time.get_ticks.return_value = 1500
        self.game.handle_match((2, 0), (2, 1))

        self.assertEqual(self.game.combo, 2)
        self.assertEqual(self.game.score, 30)

    def test_combo_resets_outside_time_window(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.mock_pygame.time.get_ticks.return_value = 4000
        self.game.handle_match((2, 0), (2, 1))

        self.assertEqual(self.game.combo, 1)
        self.assertEqual(self.game.score, 20)

    def test_combo_at_exact_time_boundary(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.mock_pygame.time.get_ticks.return_value = 1000 + COMBO_TIME_WINDOW
        self.game.handle_match((2, 0), (2, 1))

        self.assertEqual(self.game.combo, 1)

    def test_combo_just_within_boundary(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.mock_pygame.time.get_ticks.return_value = 1000 + COMBO_TIME_WINDOW - 1
        self.game.handle_match((2, 0), (2, 1))

        self.assertEqual(self.game.combo, 2)

    def test_multiple_consecutive_combos(self):
        times = [1000, 1500, 2000, 2500]
        positions = [(0, 0), (2, 0), (4, 0), (0, 3)]

        for i, t in enumerate(times):
            self.mock_pygame.time.get_ticks.return_value = t
            self.game.handle_match(positions[i], (positions[i][0], positions[i][1] + 1))

        self.assertEqual(self.game.combo, 4)
        self.assertEqual(self.game.score, 100)

    def test_score_accumulation_with_combo_break(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.mock_pygame.time.get_ticks.return_value = 1500
        self.game.handle_match((2, 0), (2, 1))

        self.mock_pygame.time.get_ticks.return_value = 5000
        self.game.handle_match((4, 0), (4, 1))

        self.assertEqual(self.game.score, 40)
        self.assertEqual(self.game.combo, 1)

    def test_combo_multiplier_applied_to_score(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 10)

        self.mock_pygame.time.get_ticks.return_value = 1500
        self.game.handle_match((2, 0), (2, 1))
        self.assertEqual(self.game.score, 30)

        self.mock_pygame.time.get_ticks.return_value = 2000
        self.game.handle_match((4, 0), (4, 1))
        self.assertEqual(self.game.score, 60)

    def test_zero_time_diff_triggers_combo(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((2, 0), (2, 1))

        self.assertEqual(self.game.combo, 2)
        self.assertEqual(self.game.score, 30)

    def test_invalid_tile_type_no_score_change(self):
        self.game.board.set_tile(0, 0, -1)
        initial_score = self.game.score
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, initial_score)

    def test_tile_type_exceeds_themes_no_score_change(self):
        self.game.board.set_tile(0, 0, len(TILE_THEMES))
        initial_score = self.game.score
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, initial_score)

    def test_out_of_bounds_position_no_score_change(self):
        initial_score = self.game.score
        self.game.handle_match((-1, 0), (0, 0))
        self.assertEqual(self.game.score, initial_score)

    def test_removed_tile_no_score_change(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        score_after_first = self.game.score

        self.game.handle_match((0, 0), (0, 2))
        self.assertEqual(self.game.score, score_after_first)

    def test_invalid_tile_no_combo_change(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.game.board.set_tile(3, 0, -1)
        self.mock_pygame.time.get_ticks.return_value = 1500
        self.game.handle_match((3, 0), (3, 1))

        self.assertEqual(self.game.combo, 1)
        self.assertEqual(self.game.score, 10)

    def test_last_match_time_updated(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.last_match_time, 1000)

        self.mock_pygame.time.get_ticks.return_value = 2000
        self.game.handle_match((2, 0), (2, 1))
        self.assertEqual(self.game.last_match_time, 2000)

    def test_combo_break_then_new_combo(self):
        self.mock_pygame.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.mock_pygame.time.get_ticks.return_value = 5000
        self.game.handle_match((2, 0), (2, 1))

        self.mock_pygame.time.get_ticks.return_value = 5500
        self.game.handle_match((4, 0), (4, 1))

        self.assertEqual(self.game.combo, 2)
        self.assertEqual(self.game.score, 40)


if __name__ == '__main__':
    unittest.main()
