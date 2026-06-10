import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from board import Board
from config import ROWS, COLS


class TestBoard(unittest.TestCase):
    def setUp(self):
        self.board = Board()
    
    def test_board_creation(self):
        self.assertEqual(len(self.board.board), ROWS)
        for row in self.board.board:
            self.assertEqual(len(row), COLS)
    
    def test_initial_remaining(self):
        self.assertEqual(self.board.remaining, ROWS * COLS)
    
    def test_all_tiles_have_pairs(self):
        tile_counts = {}
        for r in range(ROWS):
            for c in range(COLS):
                tile = self.board.get_tile(r, c)
                tile_counts[tile] = tile_counts.get(tile, 0) + 1
        
        for tile_type, count in tile_counts.items():
            self.assertEqual(count % 2, 0, f"Tile type {tile_type} has odd count: {count}")
    
    def test_get_tile_valid(self):
        tile = self.board.get_tile(0, 0)
        self.assertGreaterEqual(tile, 0)
    
    def test_get_tile_invalid(self):
        self.assertEqual(self.board.get_tile(-1, 0), -1)
        self.assertEqual(self.board.get_tile(0, -1), -1)
        self.assertEqual(self.board.get_tile(ROWS, 0), -1)
        self.assertEqual(self.board.get_tile(0, COLS), -1)
    
    def test_is_empty_initial(self):
        for r in range(ROWS):
            for c in range(COLS):
                self.assertFalse(self.board.is_empty(r, c))
    
    def test_is_empty_out_of_bounds(self):
        self.assertTrue(self.board.is_empty(-1, 0))
        self.assertTrue(self.board.is_empty(ROWS, 0))
    
    def test_remove_pair(self):
        initial_remaining = self.board.remaining
        self.board.remove_pair((0, 0), (0, 1))
        self.assertEqual(self.board.remaining, initial_remaining - 2)
        self.assertTrue(self.board.is_empty(0, 0))
        self.assertTrue(self.board.is_empty(0, 1))
