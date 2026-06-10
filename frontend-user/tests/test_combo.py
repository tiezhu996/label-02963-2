import unittest
import sys
import os
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import COMBO_TIME_WINDOW


class TestCombo(unittest.TestCase):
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

    def test_initial_combo_is_zero(self):
        self.assertEqual(self.game.combo, 0)

    def test_first_match_sets_combo_to_one(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.mock_time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.combo, 1)

    def test_second_match_within_window_increments_combo(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.game.board.set_tile(0, 2, 2)
        self.game.board.set_tile(0, 3, 2)

        self.mock_time.get_ticks.return_value = 0
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.combo, 1)

        self.mock_time.get_ticks.return_value = COMBO_TIME_WINDOW // 2
        self.game.handle_match((0, 2), (0, 3))
        self.assertEqual(self.game.combo, 2)

    def test_match_exactly_at_window_boundary_resets_combo(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.game.board.set_tile(0, 2, 2)
        self.game.board.set_tile(0, 3, 2)

        self.mock_time.get_ticks.return_value = 0
        self.game.handle_match((0, 0), (0, 1))

        self.mock_time.get_ticks.return_value = COMBO_TIME_WINDOW
        self.game.handle_match((0, 2), (0, 3))
        self.assertEqual(self.game.combo, 1)

    def test_match_beyond_window_resets_combo(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.game.board.set_tile(0, 2, 2)
        self.game.board.set_tile(0, 3, 2)

        self.mock_time.get_ticks.return_value = 0
        self.game.handle_match((0, 0), (0, 1))

        self.mock_time.get_ticks.return_value = COMBO_TIME_WINDOW + 1
        self.game.handle_match((0, 2), (0, 3))
        self.assertEqual(self.game.combo, 1)

    def test_match_just_before_window_increments_combo(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.game.board.set_tile(0, 2, 2)
        self.game.board.set_tile(0, 3, 2)

        self.mock_time.get_ticks.return_value = 0
        self.game.handle_match((0, 0), (0, 1))

        self.mock_time.get_ticks.return_value = COMBO_TIME_WINDOW - 1
        self.game.handle_match((0, 2), (0, 3))
        self.assertEqual(self.game.combo, 2)

    def test_triple_combo_within_window(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.game.board.set_tile(0, 2, 2)
        self.game.board.set_tile(0, 3, 2)
        self.game.board.set_tile(0, 4, 3)
        self.game.board.set_tile(0, 5, 3)

        self.mock_time.get_ticks.return_value = 0
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.combo, 1)

        self.mock_time.get_ticks.return_value = 500
        self.game.handle_match((0, 2), (0, 3))
        self.assertEqual(self.game.combo, 2)

        self.mock_time.get_ticks.return_value = 1000
        self.game.handle_match((0, 4), (0, 5))
        self.assertEqual(self.game.combo, 3)

    def test_combo_breaks_then_restarts(self):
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
        self.assertEqual(self.game.combo, 2)

        self.mock_time.get_ticks.return_value = 500 + COMBO_TIME_WINDOW + 100
        self.game.handle_match((0, 4), (0, 5))
        self.assertEqual(self.game.combo, 1)

    def test_reset_game_clears_combo(self):
        self.game.combo = 10
        self.game.reset_game()
        self.assertEqual(self.game.combo, 0)

    def test_last_match_time_updates(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)

        self.mock_time.get_ticks.return_value = 1234
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.last_match_time, 1234)

    def test_combo_never_negative(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        self.mock_time.get_ticks.return_value = 0
        self.game.handle_match((0, 0), (0, 1))
        self.assertGreaterEqual(self.game.combo, 0)

    def test_high_combo_accumulation(self):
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

        self.assertEqual(self.game.combo, 10)

    def test_combo_window_config_value(self):
        self.assertGreater(COMBO_TIME_WINDOW, 0)


if __name__ == '__main__':
    unittest.main()
