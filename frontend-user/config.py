ROWS = 6
COLS = 8
TILE_SIZE = 70
MARGIN = 8
BOARD_OFFSET_X = 80
BOARD_OFFSET_Y = 120

WIDTH = COLS * (TILE_SIZE + MARGIN) + BOARD_OFFSET_X * 2
HEIGHT = ROWS * (TILE_SIZE + MARGIN) + BOARD_OFFSET_Y + 80

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

BG_TOP = (25, 25, 112)
BG_BOTTOM = (138, 43, 226)

TILE_THEMES = [
    {'colors': [(255, 107, 107), (238, 82, 83)], 'symbol': 'A'},
    {'colors': [(84, 160, 255), (52, 152, 219)], 'symbol': 'B'},
    {'colors': [(46, 213, 115), (39, 174, 96)], 'symbol': 'C'},
    {'colors': [(255, 193, 7), (243, 156, 18)], 'symbol': 'D'},
    {'colors': [(155, 89, 182), (142, 68, 173)], 'symbol': 'E'},
    {'colors': [(255, 127, 80), (230, 126, 34)], 'symbol': 'F'},
    {'colors': [(0, 206, 201), (22, 160, 133)], 'symbol': 'G'},
    {'colors': [(253, 121, 168), (232, 67, 147)], 'symbol': 'H'},
    {'colors': [(116, 185, 255), (9, 132, 227)], 'symbol': 'I'},
    {'colors': [(162, 155, 254), (108, 92, 231)], 'symbol': 'J'},
    {'colors': [(253, 203, 110), (225, 177, 44)], 'symbol': 'K'},
    {'colors': [(129, 236, 236), (0, 184, 148)], 'symbol': 'L'},
]

COMBO_TIME_WINDOW = 2000
PARTICLE_COUNT = 20
FPS = 60
