import unittest
import sys
import os
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _make_mock_rect(*args):
    r = MagicMock()
    r.center = (args[0] + args[2] // 2, args[1] + args[3] // 2)
    r.collidepoint = MagicMock(return_value=True)
    return r


def _fresh_pygame_mock():
    mock = MagicMock()
    mock.time.get_ticks.return_value = 0
    mock.Rect = MagicMock(side_effect=_make_mock_rect)
    return mock


def _unload_game_modules():
    for mod in ('game', 'renderer', 'particle'):
        sys.modules.pop(mod, None)


class TestReset(unittest.TestCase):
    def setUp(self):
        self.pygame_mock = _fresh_pygame_mock()
        self._sys_patcher = patch.dict('sys.modules', {'pygame': self.pygame_mock})
        self._sys_patcher.start()
        _unload_game_modules()
        from game import Game
        from config import ROWS, COLS
        self.Game = Game
        self.ROWS = ROWS
        self.COLS = COLS
        self.game = self.Game()

    def tearDown(self):
        self._sys_patcher.stop()
        _unload_game_modules()

    def _play_some_matches(self):
        for r in range(self.ROWS):
            for c in range(self.COLS):
                self.game.board.set_tile(r, c, -1)
        self.game.board.remaining = 0

        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self.game.board.remaining = 2
        self.pygame_mock.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))

        self.game.board.set_tile(1, 0, 1)
        self.game.board.set_tile(1, 1, 1)
        self.game.board.remaining = 2
        self.pygame_mock.time.get_ticks.return_value = 1500
        self.game.handle_match((1, 0), (1, 1))

        self.game.selected = (2, 2)
        self.game.particles = [MagicMock(), MagicMock()]
        self.game.hover_tile = (3, 3)

    def test_reset_sets_score_to_zero(self):
        self._play_some_matches()
        self.assertGreater(self.game.score, 0)
        self.game.reset_game()
        self.assertEqual(self.game.score, 0)

    def test_reset_sets_combo_to_zero(self):
        self._play_some_matches()
        self.assertGreater(self.game.combo, 0)
        self.game.reset_game()
        self.assertEqual(self.game.combo, 0)

    def test_reset_clears_selected(self):
        self._play_some_matches()
        self.assertIsNotNone(self.game.selected)
        self.game.reset_game()
        self.assertIsNone(self.game.selected)

    def test_reset_clears_particles(self):
        self._play_some_matches()
        self.assertGreater(len(self.game.particles), 0)
        self.game.reset_game()
        self.assertEqual(len(self.game.particles), 0)

    def test_reset_resets_last_match_time(self):
        self._play_some_matches()
        self.assertGreater(self.game.last_match_time, 0)
        self.game.reset_game()
        self.assertEqual(self.game.last_match_time, 0)

    def test_reset_clears_hover_tile(self):
        self._play_some_matches()
        self.assertIsNotNone(self.game.hover_tile)
        self.game.reset_game()
        self.assertIsNone(self.game.hover_tile)

    def test_reset_creates_new_board(self):
        old_board = self.game.board
        self.game.reset_game()
        self.assertIsNot(self.game.board, old_board)

    def test_reset_new_board_has_full_remaining(self):
        self._play_some_matches()
        self.game.reset_game()
        self.assertEqual(self.game.board.remaining, self.ROWS * self.COLS)

    def test_reset_new_board_all_tiles_filled(self):
        self._play_some_matches()
        self.game.reset_game()
        for r in range(self.ROWS):
            for c in range(self.COLS):
                tile = self.game.board.get_tile(r, c)
                self.assertGreaterEqual(tile, 0)

    def test_reset_then_match_starts_combo_at_1(self):
        self._play_some_matches()
        self.game.reset_game()

        for r in range(self.ROWS):
            for c in range(self.COLS):
                self.game.board.set_tile(r, c, -1)
        self.game.board.set_tile(0, 0, 0)
        self.game.board.set_tile(0, 1, 0)
        self.game.board.remaining = 2

        self.pygame_mock.time.get_ticks.return_value = 1000
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.combo, 1)
        self.assertEqual(self.game.score, 10)

    def test_double_reset_is_idempotent(self):
        self._play_some_matches()
        self.game.reset_game()
        self.game.reset_game()
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.combo, 0)
        self.assertIsNone(self.game.selected)
        self.assertEqual(len(self.game.particles), 0)
        self.assertEqual(self.game.last_match_time, 0)
        self.assertIsNone(self.game.hover_tile)
        self.assertEqual(self.game.board.remaining, self.ROWS * self.COLS)

    def test_reset_from_initial_state_is_safe(self):
        self.game.reset_game()
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.combo, 0)
        self.assertIsNone(self.game.selected)
        self.assertEqual(len(self.game.particles), 0)
        self.assertEqual(self.game.last_match_time, 0)

    def test_reset_clears_particles_so_update_nothing_to_process(self):
        self._play_some_matches()
        self.game.reset_game()
        self.game.update()
        self.assertEqual(len(self.game.particles), 0)


if __name__ == '__main__':
    unittest.main()
