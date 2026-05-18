import os
import sys
import math
import random
import pygame
import time

from scripts.utils import load, load_images, Animation
from scripts.entities import PhysicsEntity, Player, Enemy
from scripts.tilemap import Tilemap
from scripts.ui import Button, TextBox, Transition

# State Constants
MENU = 0
PLAYING = 1
PAUSE = 2

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption('Man In Red')
        self.screen = pygame.display.set_mode((640, 480))
        self.display = pygame.Surface((320, 240), pygame.SRCALPHA)
        self.display_1 = pygame.Surface((320, 240))
        self.st = time.time()
        self.clock = pygame.time.Clock()
        
        self.state = MENU
        self.player_name = ""
        self.show_instructions = False
        
        # UI Elements
        self.font_large = pygame.font.SysFont('Trebuchet MS', 32, bold=True)
        self.font_main = pygame.font.SysFont('Trebuchet MS', 18)
        self.font_small = pygame.font.SysFont('Trebuchet MS', 14)
        
        self.menu_buttons = [
            Button((320, 240), (120, 40), "Start Game", self.font_main, center=True),
            Button((320, 300), (120, 40), "Instructions", self.font_main, center=True),
            Button((320, 360), (120, 40), "Quit", self.font_main, center=True)
        ]
        
        self.pause_buttons = [
            Button((320, 200), (120, 40), "Resume", self.font_main, center=True),
            Button((320, 260), (120, 40), "Main Menu", self.font_main, center=True),
            Button((320, 320), (120, 40), "Quit", self.font_main, center=True)
        ]
        
        self.name_input = TextBox((320, 160), (160, 30), self.font_main, "Enter Your Name:", center=True)
        
        self.transition = Transition('fade_in')
        
        self.movement = [False, False]
        
        self.assets = {
            'decor': load_images('tiles/decor'),
            'grass': load_images('tiles/grass'),
            'large_decor': load_images('tiles/large_decor'),
            'stone': load_images('tiles/stone'),
            'player': load('entities/player.png'),
            'background': load('background.png'),
            'enemy/idle': Animation(load_images('entities/enemy/idle'), anh=1),
            'enemy/run': Animation(load_images('entities/enemy/run'), anh=1),
            'player/idle': Animation(load_images('entities/player/idle'), anh=6),
            'player/run': Animation(load_images('entities/player/run'), anh=4),
            'player/jump': Animation(load_images('entities/player/jump')),
            'player/wall_slide': Animation(load_images('entities/player/wall_slide')),
            'gun': load('gun.png'),
            'projectile': load('projectile.png'),
        }
        
        self.sfx = {
            'jump': pygame.mixer.Sound('data/sfx/jump.wav'),
            'dash': pygame.mixer.Sound('data/sfx/dash.wav'),
            'hit': pygame.mixer.Sound('data/sfx/hit.wav'),
            'shoot': pygame.mixer.Sound('data/sfx/shoot.wav'),
        }

        self.sfx['shoot'].set_volume(0.1)
        self.sfx['hit'].set_volume(0.4)
        self.sfx['dash'].set_volume(0.1)
        self.sfx['jump'].set_volume(0.1)
        
        self.player = Player(self, (50, 50), (8, 15))
        self.tilemap = Tilemap(self)
        self.level = 0
        self.load_level(self.level)
        self.screenshake = 0
        self.phadao = False
        
    def load_level(self, map_id):
        if self.level > 3:
            with open("bangxephang.txt", "a", encoding="utf-8") as file:
                file.write(f"{self.player_name}: {time.time()-self.st:.1f}s\n")
            self.tilemap.load('data/maps/win.json')
            self.phadao = True         
        else:
            self.tilemap.load('data/maps/' + str(map_id) + '.json')

        self.enemies = []
        for spawner in self.tilemap.extract([('spawners', 0), ('spawners', 1)]):
            if spawner['variant'] == 0:
                self.player.pos = spawner['pos']
                self.player.air_time = 0
            else:
                self.enemies.append(Enemy(self, spawner['pos'], (8, 15)))
            
        self.projectiles = []
        self.player_projectiles = []
        self.scroll = [0, 0]
        self.dead = 0  
        
    def run(self):
        pygame.mixer.music.load('data/bgm.wav')
        pygame.mixer.music.set_volume(0.1)
        pygame.mixer.music.play(-1)
        
        while True:
            self.display.fill((0, 0, 0, 0))
            self.display_1.blit(self.assets['background'], (0, 0))
            
            mouse_pos = pygame.mouse.get_pos()
            clicked = pygame.mouse.get_pressed()[0]
            events = pygame.event.get()
            
            if self.state == MENU:
                self.update_menu(events, mouse_pos, clicked)
                self.render_menu()
            elif self.state == PLAYING:
                self.update_gameplay(events)
                self.render_gameplay()
            elif self.state == PAUSE:
                self.update_pause(events, mouse_pos, clicked)
                self.render_pause()
                
            if self.transition:
                self.transition.update()
                self.transition.render(self.screen)
                if self.transition.done:
                    self.transition = None

            pygame.display.update()
            self.clock.tick(60)

    def update_menu(self, events, mouse_pos, clicked):
        self.name_input.update(events)
        for i, btn in enumerate(self.menu_buttons):
            btn.update(mouse_pos, clicked)
            if btn.clicked:
                if i == 0: # Start
                    if self.name_input.text.strip():
                        self.player_name = self.name_input.text.strip()
                        self.state = PLAYING
                        self.st = time.time()
                        self.transition = Transition('fade_in')
                    else:
                        # Could add a "Please enter name" shake effect here
                        pass
                elif i == 1: # Instructions
                    self.show_instructions = True
                elif i == 2: # Quit
                    pygame.quit()
                    sys.exit()

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.show_instructions:
                        self.show_instructions = False
                    else:
                        pygame.quit()
                        sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.show_instructions:
                    self.show_instructions = False

    def render_menu(self):
        # Draw game world in background (blurred or static)
        self.render_gameplay(is_background=True)
        
        # Dim overlay
        overlay = pygame.Surface(self.screen.get_size())
        overlay.fill((0, 0, 0))
        overlay.set_alpha(150)
        self.screen.blit(overlay, (0, 0))
        
        # Title with bobbing animation
        title_y = 80 + math.sin(time.time() * 2) * 10
        title_surf = self.font_large.render("MAN IN RED", True, (255, 50, 50))
        title_rect = title_surf.get_rect(center=(320, title_y))
        
        # Basic glow effect for title
        for offset in range(3, 0, -1):
            glow = self.font_large.render("MAN IN RED", True, (150, 0, 0))
            self.screen.blit(glow, (title_rect.x + offset, title_rect.y + offset))
        self.screen.blit(title_surf, title_rect)
        
        # UI Elements
        self.name_input.render(self.screen)
        for btn in self.menu_buttons:
            btn.render(self.screen)

        if self.show_instructions:
            self.render_instructions()

    def render_instructions(self):
        overlay = pygame.Surface(self.screen.get_size())
        overlay.fill((0, 0, 0))
        overlay.set_alpha(220)
        self.screen.blit(overlay, (0, 0))
        
        y = 100
        lines = [
            "HƯỚNG DẪN TÂN THỦ",
            "",
            "1. Di chuyển bằng phím A và D.",
            "2. Nhảy bằng phím W hoặc SPACE.",
            "3. Dash bằng phím K (tiêu diệt địch).",
            "4. Bắn đạn bằng phím J.",
            "5. Tránh chướng ngại vật và đạn.",
            "6. Tiêu diệt hết địch để qua màn.",
            "",
            "Nhấn ESC hoặc CLICK để quay lại"
        ]
        
        for line in lines:
            color = (255, 255, 255) if line != lines[0] else (255, 50, 50)
            surf = self.font_main.render(line, True, color)
            rect = surf.get_rect(center=(320, y))
            self.screen.blit(surf, rect)
            y += 30

    def update_pause(self, events, mouse_pos, clicked):
        for i, btn in enumerate(self.pause_buttons):
            btn.update(mouse_pos, clicked)
            if btn.clicked:
                if i == 0: # Resume
                    self.state = PLAYING
                elif i == 1: # Menu
                    self.state = MENU
                elif i == 2: # Quit
                    pygame.quit()
                    sys.exit()

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = PLAYING

    def render_pause(self):
        self.render_gameplay(is_background=True)
        overlay = pygame.Surface(self.screen.get_size())
        overlay.fill((0, 0, 0))
        overlay.set_alpha(150)
        self.screen.blit(overlay, (0, 0))
        
        title_surf = self.font_large.render("PAUSED", True, (255, 255, 255))
        title_rect = title_surf.get_rect(center=(320, 120))
        self.screen.blit(title_surf, title_rect)
        
        for btn in self.pause_buttons:
            btn.render(self.screen)

    def update_gameplay(self, events):
        if not len(self.enemies) and self.level != 4:
            self.level += 1
            self.load_level(self.level)

        if self.dead:
            self.dead += 1
            if self.dead > 40:
                if self.phadao == False:
                    self.level = 0 
                self.load_level(self.level)
        
        self.scroll[0] += (self.player.rect().centerx - self.display.get_width() / 2 - self.scroll[0]) / 30
        self.scroll[1] += (self.player.rect().centery - self.display.get_height() / 2 - self.scroll[1]) / 30
        render_scroll = (int(self.scroll[0]), int(self.scroll[1]))
        
        for enemy in self.enemies.copy():
            kill = enemy.update(self.tilemap, (0, 0))
            if kill:
                self.enemies.remove(enemy)
                self.screenshake = max(16, self.screenshake)

        if not self.dead:
            self.player.update(self.tilemap, (self.movement[1] - self.movement[0], 0))

        for projectile in self.projectiles.copy():
            projectile[0][0] += projectile[1]
            projectile[2] += 1
            if self.tilemap.solid_check(projectile[0]):
                self.projectiles.remove(projectile)
            elif projectile[2] > 360:
                self.projectiles.remove(projectile)
            elif self.player.dashing <= 40:
                if self.player.rect().collidepoint(projectile[0]):
                    self.projectiles.remove(projectile)
                    self.dead += 1
                    self.sfx['hit'].play()
                    self.screenshake = max(32, self.screenshake)

        # Cập nhật đạn của player
        for projectile in self.player_projectiles.copy():
            projectile[0][0] += projectile[1]
            projectile[2] += 1
            img = self.assets['projectile']
            proj_rect = pygame.Rect(projectile[0][0] - img.get_width() / 2, projectile[0][1] - img.get_height() / 2, img.get_width(), img.get_height())
            if self.tilemap.solid_check(projectile[0]):
                self.player_projectiles.remove(projectile)
            elif projectile[2] > 360:
                self.player_projectiles.remove(projectile)
            else:
                # Kiểm tra va chạm với enemy
                for enemy in self.enemies.copy():
                    if enemy.rect().colliderect(proj_rect):
                        self.enemies.remove(enemy)
                        if projectile in self.player_projectiles:
                            self.player_projectiles.remove(projectile)
                        self.screenshake = max(16, self.screenshake)
                        self.sfx['hit'].play()
                        break

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = PAUSE
                if event.key == pygame.K_a:
                    self.movement[0] = True
                if event.key == pygame.K_d:
                    self.movement[1] = True
                if event.key == pygame.K_SPACE or event.key == pygame.K_w:
                    if self.player.jump():
                        self.sfx['jump'].play()
                if event.key == pygame.K_k:
                    self.player.dash()
                if event.key == pygame.K_j:
                    self.player.shoot()
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_a:
                    self.movement[0] = False
                if event.key == pygame.K_d:
                    self.movement[1] = False

    def render_gameplay(self, is_background=False):
        render_scroll = (int(self.scroll[0]), int(self.scroll[1]))
        
        # Shake effect
        if self.screenshake > 0:
            self.screenshake -= 1
        shake_offset = (random.random() * self.screenshake - self.screenshake / 2, random.random() * self.screenshake - self.screenshake / 2)
        
        self.tilemap.render(self.display, offset=render_scroll)
        
        for enemy in self.enemies:
            enemy.render(self.display, offset=render_scroll)

        if not self.dead:
            self.player.render(self.display, offset=render_scroll)

        for projectile in self.projectiles:
            img = self.assets['projectile']
            self.display.blit(img, (projectile[0][0] - img.get_width() / 2 - render_scroll[0], projectile[0][1] - img.get_height() / 2 - render_scroll[1]))

        # Vẽ đạn của player
        for projectile in self.player_projectiles:
            img = self.assets['projectile']
            self.display.blit(img, (projectile[0][0] - img.get_width() / 2 - render_scroll[0], projectile[0][1] - img.get_height() / 2 - render_scroll[1]))

        display_mask = pygame.mask.from_surface(self.display)
        display_sillhouette = display_mask.to_surface(setcolor=(0, 0, 0, 180), unsetcolor=(0, 0, 0, 0))
        for offset in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            self.display_1.blit(display_sillhouette, offset)

        self.display_1.blit(self.display, (0, 0))
        
        # Scale to screen
        scaled_surf = pygame.transform.scale(self.display_1, self.screen.get_size())
        self.screen.blit(scaled_surf, shake_offset)
        
        # HUD (only if playing)
        if not is_background:
            self.render_hud()

    def render_hud(self):
        # Level indicator
        level_text = f"LEVEL: {self.level + 1}"
        level_surf = self.font_main.render(level_text, True, (255, 255, 255))
        self.screen.blit(level_surf, (20, 20))
        
        # Timer
        time_text = f"TIME: {time.time() - self.st:.1f}s"
        time_surf = self.font_main.render(time_text, True, (255, 255, 255))
        self.screen.blit(time_surf, (20, 50))
        
        # Player name
        name_surf = self.font_small.render(f"PLAYER: {self.player_name}", True, (200, 200, 200))
        self.screen.blit(name_surf, (20, 80))

if __name__ == '__main__':
    Game().run()
