import pygame
import math

class UIElement:
    def __init__(self, pos, size, center=False):
        self.pos = list(pos)
        self.size = list(size)
        if center:
            self.rect = pygame.Rect(0, 0, self.size[0], self.size[1])
            self.rect.center = self.pos
        else:
            self.rect = pygame.Rect(self.pos[0], self.pos[1], self.size[0], self.size[1])
        self.pos = [self.rect.x, self.rect.y]
        self.visible = True

    def update(self, mouse_pos, clicked):
        pass

    def render(self, surf):
        pass

class Button(UIElement):
    def __init__(self, pos, size, text, font, color=(200, 200, 200), hover_color=(255, 255, 255), shadow_color=(50, 50, 50), center=False):
        super().__init__(pos, size, center=center)
        self.text = text
        self.font = font
        self.base_color = color
        self.hover_color = hover_color
        self.shadow_color = shadow_color
        
        self.is_hovered = False
        self.scale = 1.0
        self.target_scale = 1.0
        self.clicked = False
        
        # Pre-render text
        self.text_surf = self.font.render(self.text, True, (255, 255, 255))
        self.text_rect = self.text_surf.get_rect(center=(self.size[0]//2, self.size[1]//2))

    def update(self, mouse_pos, clicked):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        
        if self.is_hovered:
            self.target_scale = 1.1
            if clicked:
                self.clicked = True
            else:
                self.clicked = False
        else:
            self.target_scale = 1.0
            self.clicked = False
            
        # Smooth scaling animation
        self.scale += (self.target_scale - self.scale) * 0.2

    def render(self, surf):
        if not self.visible:
            return
            
        # Calculate scaled dimensions
        scaled_width = int(self.size[0] * self.scale)
        scaled_height = int(self.size[1] * self.scale)
        scaled_rect = pygame.Rect(0, 0, scaled_width, scaled_height)
        scaled_rect.center = self.rect.center
        
        # Shadow
        shadow_rect = scaled_rect.copy()
        shadow_rect.x += 4
        shadow_rect.y += 4
        pygame.draw.rect(surf, self.shadow_color, shadow_rect, border_radius=8)
        
        # Main Button
        color = self.hover_color if self.is_hovered else self.base_color
        pygame.draw.rect(surf, color, scaled_rect, border_radius=8)
        pygame.draw.rect(surf, (0, 0, 0), scaled_rect, width=2, border_radius=8)
        
        # Text
        text_scaled = pygame.transform.scale(self.text_surf, (int(self.text_surf.get_width() * self.scale), int(self.text_surf.get_height() * self.scale)))
        text_rect = text_scaled.get_rect(center=scaled_rect.center)
        
        # Text shadow for better readability
        shadow_text = self.font.render(self.text, True, (0, 0, 0))
        shadow_text_scaled = pygame.transform.scale(shadow_text, text_scaled.get_size())
        surf.blit(shadow_text_scaled, (text_rect.x + 1, text_rect.y + 1))
        surf.blit(text_scaled, text_rect)

class TextBox(UIElement):
    def __init__(self, pos, size, font, label="", center=False):
        super().__init__(pos, size, center=center)
        self.font = font
        self.label = label
        self.text = ""
        self.active = False
        self.cursor_visible = True
        self.cursor_timer = 0
        
    def update(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.rect.collidepoint(event.pos):
                    self.active = True
                else:
                    self.active = False
            if self.active and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif event.key == pygame.K_RETURN:
                    self.active = False
                else:
                    if len(self.text) < 15: # Limit length
                        self.text += event.unicode
                        
        self.cursor_timer += 1
        if self.cursor_timer >= 30:
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0

    def render(self, surf):
        # Label
        label_surf = self.font.render(self.label, True, (255, 255, 255))
        label_rect = label_surf.get_rect(midbottom=(self.rect.centerx, self.rect.top - 5))
        surf.blit(label_surf, label_rect)
        
        # Box
        bg_color = (60, 60, 60) if self.active else (40, 40, 40)
        pygame.draw.rect(surf, bg_color, self.rect, border_radius=5)
        pygame.draw.rect(surf, (200, 200, 200) if self.active else (100, 100, 100), self.rect, width=2, border_radius=5)
        
        # Text content
        text_surf = self.font.render(self.text, True, (255, 255, 255))
        surf.blit(text_surf, (self.pos[0] + 10, self.pos[1] + (self.size[1] - text_surf.get_height()) // 2))
        
        # Cursor
        if self.active and self.cursor_visible:
            cursor_x = self.pos[0] + 10 + text_surf.get_width() + 2
            pygame.draw.line(surf, (255, 255, 255), (cursor_x, self.pos[1] + 5), (cursor_x, self.pos[1] + self.size[1] - 5), 2)

class Transition:
    def __init__(self, mode='fade', speed=5):
        self.mode = mode
        self.speed = speed
        self.alpha = 255 if mode == 'fade_in' else 0
        self.done = False
        
    def update(self):
        if self.mode == 'fade_in':
            self.alpha = max(0, self.alpha - self.speed)
            if self.alpha == 0:
                self.done = True
        elif self.mode == 'fade_out':
            self.alpha = min(255, self.alpha + self.speed)
            if self.alpha == 255:
                self.done = True
                
    def render(self, surf):
        overlay = pygame.Surface(surf.get_size())
        overlay.fill((0, 0, 0))
        overlay.set_alpha(self.alpha)
        surf.blit(overlay, (0, 0))
