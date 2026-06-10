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


class TestScoring(unittest.TestCase):
    def setUp(self):
        self.pygame_mock = _fresh_pygame_mock()
        self._sys_patcher = patch.dict('sys.modules', {'pygame': self.pygame_mock})
        self._sys_patcher.start()
        _unload_game_modules()
        from game import Game
        from config import ROWS, COLS, COMBO_TIME_WINDOW
        self.Game = Game
        self.ROWS = ROWS
        self.COLS = COLS
        self.COMBO_TIME_WINDOW = COMBO_TIME_WINDOW
        self.game = self.Game()

    def tearDown(self):
        self._sys_patcher.stop()
        _unload_game_modules()

    def _place_connectable_pair(self, pos1, pos2, tile_type=0):
        r1, c1 = pos1
        r2, c2 = pos2
        self.game.board.set_tile(r1, c1, tile_type)
        self.game.board.set_tile(r2, c2, tile_type)
        for r in range(self.ROWS):
            for c in range(self.COLS):
                if (r, c) != pos1 and (r, c) != pos2:
                    self.game.board.set_tile(r, c, -1)
        self.game.board.remaining = 2

    def _mock_ticks(self, t):
        self.pygame_mock.time.get_ticks.return_value = t

    def test_initial_score_zero(self):
        self.assertEqual(self.game.score, 0)

    def test_initial_combo_zero(self):
        self.assertEqual(self.game.combo, 0)

    def test_first_match_scores_10(self):
        self._place_connectable_pair((0, 0), (0, 1))
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 10)

    def test_first_match_combo_is_1(self):
        self._place_connectable_pair((0, 0), (0, 1))
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.combo, 1)

    def test_second_match_within_window_doubles_score(self):
        self._place_connectable_pair((0, 0), (0, 1))
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 10)

        self._place_connectable_pair((1, 0), (1, 1))
        self._mock_ticks(1000 + self.COMBO_TIME_WINDOW - 1)
        self.game.handle_match((1, 0), (1, 1))
        self.assertEqual(self.game.score, 30)
        self.assertEqual(self.game.combo, 2)

    def test_third_match_within_window_triples_add(self):
        self._place_connectable_pair((0, 0), (0, 1))
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))

        self._place_connectable_pair((1, 0), (1, 1))
        self._mock_ticks(1500)
        self.game.handle_match((1, 0), (1, 1))

        self._place_connectable_pair((2, 0), (2, 1))
        self._mock_ticks(2000)
        self.game.handle_match((2, 0), (2, 1))
        self.assertEqual(self.game.combo, 3)
        self.assertEqual(self.game.score, 60)

    def test_match_after_window_resets_combo(self):
        self._place_connectable_pair((0, 0), (0, 1))
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.combo, 1)

        self._place_connectable_pair((1, 0), (1, 1))
        self._mock_ticks(1000 + self.COMBO_TIME_WINDOW + 1)
        self.game.handle_match((1, 0), (1, 1))
        self.assertEqual(self.game.combo, 1)
        self.assertEqual(self.game.score, 20)

    def test_match_at_exact_window_boundary_resets_combo(self):
        self._place_connectable_pair((0, 0), (0, 1))
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))

        self._place_connectable_pair((1, 0), (1, 1))
        self._mock_ticks(1000 + self.COMBO_TIME_WINDOW)
        self.game.handle_match((1, 0), (1, 1))
        self.assertEqual(self.game.combo, 1)
        self.assertEqual(self.game.score, 20)

    def test_match_just_inside_window_triggers_combo(self):
        self._place_connectable_pair((0, 0), (0, 1))
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))

        self._place_connectable_pair((1, 0), (1, 1))
        self._mock_ticks(1000 + self.COMBO_TIME_WINDOW - 1)
        self.game.handle_match((1, 0), (1, 1))
        self.assertEqual(self.game.combo, 2)

    def test_consecutive_combos_accumulate_score(self):
        expected_score = 0
        for i in range(5):
            self._place_connectable_pair((i % self.ROWS, 0), (i % self.ROWS, 1))
            self._mock_ticks(1000 + i * 500)
            self.game.handle_match((i % self.ROWS, 0), (i % self.ROWS, 1))
            expected_score += 10 * (i + 1)
        self.assertEqual(self.game.combo, 5)
        self.assertEqual(self.game.score, expected_score)

    def test_handle_match_invalid_tile_type_negative_does_nothing(self):
        self.game.board.set_tile(0, 0, -1)
        self.game.board.set_tile(0, 1, -1)
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.combo, 0)

    def test_handle_match_tile_type_out_of_range_does_nothing(self):
        out_of_range = 999
        self.game.board.set_tile(0, 0, out_of_range)
        self.game.board.set_tile(0, 1, out_of_range)
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.combo, 0)

    def test_handle_match_updates_last_match_time(self):
        self._place_connectable_pair((0, 0), (0, 1))
        self._mock_ticks(5432)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.last_match_time, 5432)

    def test_handle_match_clears_tiles(self):
        self._place_connectable_pair((0, 0), (0, 1))
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))
        self.assertTrue(self.game.board.is_empty(0, 0))
        self.assertTrue(self.game.board.is_empty(0, 1))

    def test_handle_match_decrements_remaining(self):
        self._place_connectable_pair((0, 0), (0, 1))
        initial = self.game.board.remaining
        self._mock_ticks(1000)
        self.game.handle_match((0, 0), (0, 1))
        self.assertEqual(self.game.board.remaining, initial - 2)


if __name__ == '__main__':
    unittest.main()
