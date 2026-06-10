import pygame
import random
from config import (
    WIDTH, HEIGHT, WHITE, BG_TOP, BG_BOTTOM, TILE_SIZE, 
    TILE_THEMES, ROWS, COLS
)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        # 尝试加载中文字体
        chinese_font = self._find_chinese_font()
        self.title_font = pygame.font.Font(chinese_font, 42) if chinese_font else pygame.font.Font(None, 48)
        self.score_font = pygame.font.Font(None, 36)
        self.symbol_font = pygame.font.Font(None, 42)
        self.bg_surface = self._create_gradient_bg()
    
    def _find_chinese_font(self):
        """查找系统中可用的中文字体"""
        font_paths = [
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
            "/System/Library/Fonts/PingFang.ttc",  # macOS
            "/System/Library/Fonts/STHeiti Light.ttc",  # macOS
            "C:/Windows/Fonts/msyh.ttc",  # Windows 微软雅黑
        ]
        for path in font_paths:
            try:
                if pygame.font.Font(path, 12):
                    return path
            except:
                continue
        return None
    
    def _create_gradient_bg(self):
        surface = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * ratio)
            g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * ratio)
            b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))
        
        for _ in range(15):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            radius = random.randint(20, 80)
            alpha = random.randint(10, 30)
            circle_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(circle_surf, (255, 255, 255, alpha), (radius, radius), radius)
            surface.blit(circle_surf, (x - radius, y - radius))
        
        return surface
    
    def draw_background(self):
        self.screen.blit(self.bg_surface, (0, 0))
    
    def draw_title(self):
        pass  # 不显示标题

    def draw_rounded_rect_gradient(self, rect, colors, radius=15):
        color1, color2 = colors
        temp_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        
        for y in range(rect.height):
            ratio = y / rect.height
            r = int(color1[0] + (color2[0] - color1[0]) * ratio)
            g = int(color1[1] + (color2[1] - color1[1]) * ratio)
            b = int(color1[2] + (color2[2] - color1[2]) * ratio)
            pygame.draw.line(temp_surf, (r, g, b), (0, y), (rect.width, y))
        
        mask = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, rect.width, rect.height), border_radius=radius)
        
        temp_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        self.screen.blit(temp_surf, rect.topleft)
    
    def draw_score_panel(self, score, remaining, combo):
        score_bg = pygame.Rect(20, 70, 180, 35)
        self.draw_rounded_rect_gradient(score_bg, [(80, 80, 120), (60, 60, 100)], radius=10)
        score_surf = self.score_font.render(f"Score: {score}", True, WHITE)
        self.screen.blit(score_surf, (30, 77))
        
        remain_bg = pygame.Rect(210, 70, 150, 35)
        self.draw_rounded_rect_gradient(remain_bg, [(80, 80, 120), (60, 60, 100)], radius=10)
        remain_surf = self.score_font.render(f"Left: {remaining}", True, WHITE)
        self.screen.blit(remain_surf, (220, 77))
        
        if combo > 1:
            combo_surf = self.score_font.render(f"Combo x{combo}!", True, (255, 215, 0))
            self.screen.blit(combo_surf, (380, 77))
    
    def draw_button(self, text, rect, hover=False):
        colors = [(100, 200, 255), (50, 150, 220)] if not hover else [(130, 220, 255), (80, 180, 240)]
        
        shadow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 50), (0, 0, rect.width, rect.height), border_radius=20)
        self.screen.blit(shadow, (rect.x + 3, rect.y + 3))
        
        self.draw_rounded_rect_gradient(rect, colors, radius=20)
        pygame.draw.rect(self.screen, (255, 255, 255, 150), rect, 2, border_radius=20)
        
        text_surf = self.score_font.render(text, True, WHITE)
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)
    
    def draw_tile(self, rect, tile_type, is_selected=False, is_hovered=False):
        theme = TILE_THEMES[tile_type]
        
        offset_y = 0
        scale = 1.0
        if is_selected:
            offset_y = -5
            scale = 1.05
        elif is_hovered:
            offset_y = -3
            scale = 1.02
        
        if scale != 1.0:
            new_size = int(TILE_SIZE * scale)
            diff = (new_size - TILE_SIZE) // 2
            rect = pygame.Rect(rect.x - diff, rect.y - diff + offset_y, new_size, new_size)
        else:
            rect = pygame.Rect(rect.x, rect.y + offset_y, rect.width, rect.height)
        
        shadow_rect = rect.copy()
        shadow_rect.y += 5
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0, 0, 0, 60), (0, 0, shadow_rect.width, shadow_rect.height), border_radius=15)
        self.screen.blit(shadow_surf, shadow_rect.topleft)
        
        self.draw_rounded_rect_gradient(rect, theme['colors'], radius=15)
        
        if is_selected:
            glow_surf = pygame.Surface((rect.width + 10, rect.height + 10), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (255, 255, 255, 100), (0, 0, rect.width + 10, rect.height + 10), border_radius=18)
            self.screen.blit(glow_surf, (rect.x - 5, rect.y - 5))
        
        pygame.draw.rect(self.screen, (255, 255, 255, 180), rect, 2, border_radius=15)
        
        symbol_surf = self.symbol_font.render(theme['symbol'], True, WHITE)
        symbol_rect = symbol_surf.get_rect(center=rect.center)
        self.screen.blit(symbol_surf, symbol_rect)
    
    def draw_message(self, text, color):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        msg_rect = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2 - 50, 400, 100)
        self.draw_rounded_rect_gradient(msg_rect, [(60, 60, 100), (40, 40, 80)], radius=20)
        pygame.draw.rect(self.screen, (255, 255, 255, 100), msg_rect, 3, border_radius=20)
        
        msg_font = pygame.font.Font(None, 56)
        msg = msg_font.render(text, True, color)
        msg_rect = msg.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.screen.blit(msg, msg_rect)
