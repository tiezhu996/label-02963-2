import pygame
from config import WIDTH, HEIGHT, ROWS, COLS, TILE_THEMES, COMBO_TIME_WINDOW, PARTICLE_COUNT, FPS
from board import Board
from renderer import Renderer
from particle import Particle


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('LianLianKan')
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)
        self.reset_game()
    
    def reset_game(self):
        self.board = Board()
        self.selected = None
        self.score = 0
        self.particles = []
        self.combo = 0
        self.last_match_time = 0
        self.hover_tile = None
    
    def spawn_particles(self, rect, color):
        cx, cy = rect.center
        for _ in range(PARTICLE_COUNT):
            self.particles.append(Particle(cx, cy, color))
    
    def handle_match(self, pos1, pos2):
        r1, c1 = pos1
        tile_type = self.board.get_tile(r1, c1)
        
        if tile_type < 0 or tile_type >= len(TILE_THEMES):
            return
        
        color = TILE_THEMES[tile_type]['colors'][0]
        self.spawn_particles(self.board.get_tile_rect(*pos1), color)
        self.spawn_particles(self.board.get_tile_rect(*pos2), color)
        
        self.board.remove_pair(pos1, pos2)
        
        current_time = pygame.time.get_ticks()
        if current_time - self.last_match_time < COMBO_TIME_WINDOW:
            self.combo += 1
        else:
            self.combo = 1
        self.last_match_time = current_time
        
        self.score += 10 * self.combo

    def handle_click(self, pos):
        restart_rect = pygame.Rect(WIDTH - 130, 65, 110, 40)
        if restart_rect.collidepoint(pos):
            self.reset_game()
            return
        
        tile_pos = self.board.get_tile_at_pos(pos)
        if tile_pos is None:
            return
        
        r, c = tile_pos
        if self.board.is_empty(r, c):
            return
        
        if self.selected is None:
            self.selected = tile_pos
        else:
            if self.board.can_connect(self.selected, tile_pos):
                self.handle_match(self.selected, tile_pos)
            self.selected = None
    
    def update(self):
        self.particles = [p for p in self.particles if p.update()]
    
    def draw(self):
        self.renderer.draw_background()
        self.renderer.draw_title()
        self.renderer.draw_score_panel(self.score, self.board.remaining, self.combo)
        
        restart_rect = pygame.Rect(WIDTH - 130, 65, 110, 40)
        mouse_pos = pygame.mouse.get_pos()
        hover = restart_rect.collidepoint(mouse_pos)
        self.renderer.draw_button("Restart", restart_rect, hover)
        
        for r in range(ROWS):
            for c in range(COLS):
                tile = self.board.get_tile(r, c)
                if tile != -1:
                    rect = self.board.get_tile_rect(r, c)
                    is_selected = self.selected == (r, c)
                    is_hovered = self.hover_tile == (r, c)
                    self.renderer.draw_tile(rect, tile, is_selected, is_hovered)
        
        for p in self.particles:
            p.draw(self.screen)
        
        if self.board.is_complete():
            self.renderer.draw_message('You Win!', (50, 205, 50))
        elif not self.board.has_valid_moves() and self.board.remaining > 0:
            self.renderer.draw_message('No Moves! Press R', (255, 99, 71))
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            mouse_pos = pygame.mouse.get_pos()
            self.hover_tile = self.board.get_tile_at_pos(mouse_pos)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
            
            self.update()
            self.draw()
            self.clock.tick(FPS)
