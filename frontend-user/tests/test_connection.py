import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from board import Board
from config import ROWS, COLS


class TestConnection(unittest.TestCase):
    def setUp(self):
        self.board = Board()
        for r in range(ROWS):
            for c in range(COLS):
                self.board.set_tile(r, c, -1)
    
    def test_same_position_not_connectable(self):
        self.board.set_tile(0, 0, 1)
        self.assertFalse(self.board.can_connect((0, 0), (0, 0)))
    
    def test_different_types_not_connectable(self):
        self.board.set_tile(0, 0, 1)
        self.board.set_tile(0, 1, 2)
        self.assertFalse(self.board.can_connect((0, 0), (0, 1)))
    
    def test_direct_horizontal_connection(self):
        self.board.set_tile(0, 0, 1)
        self.board.set_tile(0, 2, 1)
        self.assertTrue(self.board.can_connect((0, 0), (0, 2)))
    
    def test_direct_vertical_connection(self):
        self.board.set_tile(0, 0, 1)
        self.board.set_tile(2, 0, 1)
        self.assertTrue(self.board.can_connect((0, 0), (2, 0)))
    
    def test_blocked_horizontal_connection(self):
        self.board.set_tile(0, 0, 1)
        self.board.set_tile(0, 1, 2)
        self.board.set_tile(0, 2, 1)
        self.assertFalse(self.board.can_connect((0, 0), (0, 2)))
    
    def test_one_corner_connection(self):
        self.board.set_tile(0, 0, 1)
        self.board.set_tile(1, 1, 1)
        self.assertTrue(self.board.can_connect((0, 0), (1, 1)))
    
    def test_empty_tile_not_connectable(self):
        self.board.set_tile(0, 0, -1)
        self.board.set_tile(0, 1, -1)
        self.assertFalse(self.board.can_connect((0, 0), (0, 1)))


if __name__ == '__main__':
    unittest.main()
