import unittest
import sys
import os
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestGame(unittest.TestCase):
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

        from game import Game
        self.Game = Game
        self.game = Game()

    def tearDown(self):
        self.display_patcher.stop()
        self.time_patcher.stop()
        self.mouse_patcher.stop()
        self.renderer_patcher.stop()

    def test_initial_score(self):
        self.assertEqual(self.game.score, 0)

    def test_initial_combo(self):
        self.assertEqual(self.game.combo, 0)

    def test_initial_selected(self):
        self.assertIsNone(self.game.selected)

    def test_initial_particles(self):
        self.assertEqual(self.game.particles, [])

    def test_initial_last_match_time(self):
        self.assertEqual(self.game.last_match_time, 0)

    def test_reset_game_resets_score(self):
        self.game.score = 100
        self.game.reset_game()
        self.assertEqual(self.game.score, 0)

    def test_reset_game_resets_combo(self):
        self.game.combo = 5
        self.game.reset_game()
        self.assertEqual(self.game.combo, 0)

    def test_reset_game_resets_selected(self):
        self.game.selected = (0, 0)
        self.game.reset_game()
        self.assertIsNone(self.game.selected)

    def test_reset_game_resets_particles(self):
        self.game.particles = [MagicMock(), MagicMock()]
        self.game.reset_game()
        self.assertEqual(self.game.particles, [])

    def test_reset_game_resets_last_match_time(self):
        self.game.last_match_time = 5000
        self.game.reset_game()
        self.assertEqual(self.game.last_match_time, 0)

    def test_reset_game_creates_new_board(self):
        old_board = self.game.board
        self.game.reset_game()
        self.assertIsNot(self.game.board, old_board)

    def test_handle_match_removes_tiles(self):
        self.game.board.set_tile(0, 0, 1)
        self.game.board.set_tile(0, 1, 1)
        initial_remaining = self.game.board.remaining
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.board.remaining, initial_remaining - 2)
        self.assertTrue(self.game.board.is_empty(0, 0))
        self.assertTrue(self.game.board.is_empty(0, 1))

    def test_handle_match_invalid_tile_type_no_score(self):
        self.game.board.set_tile(0, 0, 999)
        self.game.board.set_tile(0, 1, 999)
        initial_score = self.game.score
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, initial_score)

    def test_handle_match_negative_tile_type_no_score(self):
        self.game.board.set_tile(0, 0, -1)
        self.game.board.set_tile(0, 1, -1)
        initial_score = self.game.score
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, initial_score)

    def test_handle_click_empty_tile_no_selection(self):
        self.game.board.set_tile(0, 0, -1)
        rect = self.game.board.get_tile_rect(0, 0)
        self.game.handle_click(rect.center)
        self.assertIsNone(self.game.selected)

    def test_handle_click_first_tile_selects(self):
        self.game.board.set_tile(0, 0, 1)
        rect = self.game.board.get_tile_rect(0, 0)
        self.game.handle_click(rect.center)
        self.assertEqual(self.game.selected, (0, 0))

    def test_handle_click_second_same_tile_deselects(self):
        self.game.board.set_tile(0, 0, 1)
        rect = self.game.board.get_tile_rect(0, 0)
        self.game.handle_click(rect.center)
        self.game.handle_click(rect.center)
        self.assertIsNone(self.game.selected)


if __name__ == '__main__':
    unittest.main()
