import random
from config import ROWS, COLS, TILE_SIZE, MARGIN, BOARD_OFFSET_X, BOARD_OFFSET_Y, TILE_THEMES


class Board:
    def __init__(self):
        self.board = self._create_board()
        self.remaining = ROWS * COLS
    
    def _create_board(self):
        total_tiles = ROWS * COLS
        if total_tiles % 2 != 0:
            raise ValueError("Board size must have even number of tiles")
        
        num_pairs = total_tiles // 2
        num_types = len(TILE_THEMES)
        
        if num_types == 0:
            raise ValueError("No tile themes configured")
        
        tiles = []
        for i in range(num_pairs):
            tile_type = i % num_types
            tiles.extend([tile_type, tile_type])
        
        random.shuffle(tiles)
        
        board = []
        idx = 0
        for r in range(ROWS):
            row = []
            for c in range(COLS):
                row.append(tiles[idx])
                idx += 1
            board.append(row)
        return board
    
    def get_tile(self, row, col):
        if not self._is_valid_position(row, col):
            return -1
        return self.board[row][col]
    
    def set_tile(self, row, col, value):
        if self._is_valid_position(row, col):
            self.board[row][col] = value
    
    def _is_valid_position(self, row, col):
        return 0 <= row < ROWS and 0 <= col < COLS
    
    def is_empty(self, row, col):
        if not self._is_valid_position(row, col):
            return True
        return self.board[row][col] == -1
    
    def remove_pair(self, pos1, pos2):
        r1, c1 = pos1
        r2, c2 = pos2
        
        if not self._is_valid_position(r1, c1) or not self._is_valid_position(r2, c2):
            return False
        
        self.board[r1][c1] = -1
        self.board[r2][c2] = -1
        self.remaining -= 2
        return True
    
    def get_tile_rect(self, row, col):
        import pygame
        x = BOARD_OFFSET_X + col * (TILE_SIZE + MARGIN)
        y = BOARD_OFFSET_Y + row * (TILE_SIZE + MARGIN)
        return pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
    
    def get_tile_at_pos(self, pos):
        x, y = pos
        col = (x - BOARD_OFFSET_X) // (TILE_SIZE + MARGIN)
        row = (y - BOARD_OFFSET_Y) // (TILE_SIZE + MARGIN)
        
        if self._is_valid_position(row, col):
            rect = self.get_tile_rect(row, col)
            if rect.collidepoint(pos):
                return (row, col)
        return None
    
    def can_connect(self, pos1, pos2):
        r1, c1 = pos1
        r2, c2 = pos2
        
        if not self._is_valid_position(r1, c1) or not self._is_valid_position(r2, c2):
            return False
        
        if self.board[r1][c1] != self.board[r2][c2]:
            return False
        if pos1 == pos2:
            return False
        if self.board[r1][c1] == -1:
            return False
        
        if self._check_line(pos1, pos2):
            return True
        if self._check_one_corner(pos1, pos2):
            return True
        if self._check_two_corners(pos1, pos2):
            return True
        
        return False
    
    def _check_line(self, pos1, pos2):
        r1, c1 = pos1
        r2, c2 = pos2
        
        if r1 == r2:
            min_c, max_c = min(c1, c2), max(c1, c2)
            for c in range(min_c + 1, max_c):
                if not self.is_empty(r1, c):
                    return False
            return True
        
        if c1 == c2:
            min_r, max_r = min(r1, r2), max(r1, r2)
            for r in range(min_r + 1, max_r):
                if not self.is_empty(r, c1):
                    return False
            return True
        
        return False
    
    def _check_one_corner(self, pos1, pos2):
        r1, c1 = pos1
        r2, c2 = pos2
        
        if self.is_empty(r1, c2):
            if self._check_line(pos1, (r1, c2)) and self._check_line((r1, c2), pos2):
                return True
        
        if self.is_empty(r2, c1):
            if self._check_line(pos1, (r2, c1)) and self._check_line((r2, c1), pos2):
                return True
        
        return False
    
    def _check_two_corners(self, pos1, pos2):
        r1, c1 = pos1
        r2, c2 = pos2
        
        for c in range(-1, COLS + 1):
            if c == c1 or c == c2:
                continue
            if self.is_empty(r1, c) and self.is_empty(r2, c):
                p1, p2 = (r1, c), (r2, c)
                if self._check_line(pos1, p1) and self._check_line(p1, p2) and self._check_line(p2, pos2):
                    return True
        
        for r in range(-1, ROWS + 1):
            if r == r1 or r == r2:
                continue
            if self.is_empty(r, c1) and self.is_empty(r, c2):
                p1, p2 = (r, c1), (r, c2)
                if self._check_line(pos1, p1) and self._check_line(p1, p2) and self._check_line(p2, pos2):
                    return True
        
        return False
    
    def has_valid_moves(self):
        tiles = []
        for r in range(ROWS):
            for c in range(COLS):
                if self.board[r][c] != -1:
                    tiles.append((r, c))
        
        for i in range(len(tiles)):
            for j in range(i + 1, len(tiles)):
                if self.board[tiles[i][0]][tiles[i][1]] == self.board[tiles[j][0]][tiles[j][1]]:
                    if self.can_connect(tiles[i], tiles[j]):
                        return True
        return False
    
    def is_complete(self):
        return self.remaining == 0
