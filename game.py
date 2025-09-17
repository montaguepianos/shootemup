import os, sys, json, math, random, copy, pygame
from moviepy.video.io.VideoFileClip import VideoFileClip

# --------------------------------------------------
# Global Constants and Configuration
# --------------------------------------------------
WIDTH = 480
HEIGHT = 600
FPS = 60
SCROLL_SPEED = 1
BG_MUSIC_VOLUME = 0.8

# Colours
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED   = (196, 0, 0)
GREEN = (0, 255, 0)
BLUE  = (0, 0, 255)
PINK  = (255, 105, 180)
LIGHT_BLUE = (188, 233, 235)

# Volume Settings
BULLET_SOUND_VOLUME = 0.2
PLAYER_DAMAGE_VOLUME = 0.5
ENEMY_HIT_VOLUME = 0.5
PLAYER_EXPLOSION_VOLUME = 0.5

# Custom Events
SLOW_EFFECT_END_EVENT = pygame.USEREVENT + 1
DOUBLE_SCORE_END_EVENT = pygame.USEREVENT + 2

# Global game variables
overall_score = 0
level_progress = 0
SLOW_EFFECT_ACTIVE = False
slow_multiplier = 1.0
score_multiplier = 1.0
DOUBLE_SCORE_ACTIVE = False
game_mode = "normal"  # global game mode (normal/easy)

def resource_path(relative_path):
    """Get the absolute path to a resource in both dev and PyInstaller modes."""
    try:
        # When running in a PyInstaller bundle
        base_path = sys._MEIPASS
    except AttributeError:
        # When running normally
        base_path = os.path.dirname(__file__)
    return os.path.join(base_path, relative_path)

# --------------------------------------------------
# Level Configurations
# --------------------------------------------------
LEVELS = {
    1: {
        'background_image': 'assets/level1-bg.png',
        'background_music': 'assets/fx/bg-music.mp3',
        'waves': [
            {'wave_number': 1, 'enemy_patterns': [
                {'type': 'Enemy', 'count': 3, 'speed_range': (2, 3)}
            ]},
            {'wave_number': 2, 'enemy_patterns': [
                {'type': 'Enemy', 'count': 3, 'speed_range': (2, 4)},
                {'type': 'Enemy2', 'count': 3, 'speed_range': (2, 4),
                 'move_style': 'circular', 'angular_speed': 0.1, 'radius': 60},
            ]},
            {'wave_number': 3, 'enemy_patterns': [
                {'type': 'Enemy', 'count': 5, 'speed_range': (3, 4)},
                {'type': 'Enemy3', 'count': 1, 'speed_range': (2, 4),
                 'move_style': 'circular', 'angular_speed': 0.1, 'radius': 60},
            ]},
            {'wave_number': 4, 'enemy_patterns': [
                {'type': 'Enemy2', 'count': 6, 'speed_range': (3, 5),
                 'move_style': 'circular', 'angular_speed': 0.1, 'radius': 60},
                {'type': 'Enemy', 'count': 4, 'speed_range': (3, 5)},
            ]},
            {'wave_number': 5, 'enemy_patterns': [
                {'type': 'Enemy', 'count': 3, 'speed_range': (4, 6)},
                {'type': 'Enemy3', 'count': 1, 'speed_range': (2, 4),
                 'move_style': 'circular', 'angular_speed': 0.1, 'radius': 60},
                {'type': 'Enemy2', 'count': 5, 'speed_range': (3, 4),
                 'move_style': 'circular', 'angular_speed': 0.1, 'radius': 90},
            ]},
        ],
        'powerups': {
            'next_bomb_threshold': 66,
            'next_health_threshold': 192,
            'next_triple_threshold': 65,
            'next_missile_threshold': 45,
            'next_mega_health_threshold': 330,
            'next_five_flames_threshold': 180,
            'next_slow_threshold': 220,
            'next_double_score_threshold': 120, 
        },
        'boss': {
            'class': 'Boss',
            'music': resource_path('assets/fx/boss1.mp3'),
        },
        'max_enemies': 5,
        'min_enemies': 3,
    },
    2: {
        'background_image': 'assets/level2-bg.png',
        'background_music': 'assets/fx/bg-music2.mp3',
        'waves': [
            {'wave_number': 1, 'enemy_patterns': [
                {'type': 'Enemy', 'count': 8, 'speed_range': (3, 4)},
                {'type': 'Enemy2', 'count': 3, 'speed_range': (2, 3)},
            ]},
            {'wave_number': 2, 'enemy_patterns': [
                {'type': 'Enemy2', 'count': 4, 'speed_range': (3, 4),
                 'move_style': 'chain', 'chain_delay': 0.5, 'chain_spacing': 20},
                {'type': 'Enemy', 'count': 6, 'speed_range': (4, 6)},
            ]},
            {'wave_number': 3, 'enemy_patterns': [
                {'type': 'Enemy', 'count': 8, 'speed_range': (4, 6),
                 'move_style': 'chain', 'chain_delay': 0.4, 'chain_spacing': 15},
                {'type': 'Enemy2', 'count': 2, 'speed_range': (4, 6),
                 'move_style': 'circular', 'angular_speed': 0.15, 'radius': 70},
                {'type': 'Enemy3', 'count': 1, 'speed_range': (4, 6),
                 'move_style': 'circular', 'angular_speed': 0.15, 'radius': 70},
            ]},
            {'wave_number': 4, 'enemy_patterns': [
                {'type': 'Enemy2', 'count': 5, 'speed_range': (5, 6),
                 'move_style': 'chain', 'chain_delay': 0.3, 'chain_spacing': 10},
                {'type': 'Enemy', 'count': 6, 'speed_range': (5, 6)},
                {'type': 'Enemy3', 'count': 3, 'speed_range': (5, 6),
                 'move_style': 'circular', 'angular_speed': 0.2, 'radius': 80},
            ]},
            {'wave_number': 5, 'enemy_patterns': [
                {'type': 'Enemy', 'count': 5, 'speed_range': (5, 6),
                 'move_style': 'chain', 'chain_delay': 0.2, 'chain_spacing': 8},
                {'type': 'Enemy2', 'count': 7, 'speed_range': (5, 6),
                 'move_style': 'circular', 'angular_speed': 0.2, 'radius': 90},
            ]},
        ],
        'powerups': {
            'next_bomb_threshold': 66,
            'next_health_threshold': 175,
            'next_triple_threshold': 10,
            'next_missile_threshold': 45,
            'next_mega_health_threshold': 1,
            'next_five_flames_threshold': 312,
            'next_slow_threshold': 20,
            'next_double_score_threshold': 120,  
        },
        'boss': {
            'class': 'Boss2',
            'music': resource_path('assets/fx/boss1.mp3'),
        },
        'max_enemies': 7,
        'min_enemies': 4,
    },
    3: {
        'background_image': 'assets/level3-bg.png',
        'background_music': 'assets/fx/bg-music3.mp3',
        'waves': [
            {'wave_number': 1, 'enemy_patterns': [
                {'type': 'Enemy2', 'count': 2, 'speed_range': (2, 3),
                 'move_style': 'chain', 'chain_delay': 0.5, 'chain_spacing': 25},
            ]},
            {'wave_number': 2, 'enemy_patterns': [
                {'type': 'Enemy3', 'count': 2, 'speed_range': (3, 4),
                 'move_style': 'circular', 'angular_speed': 0.25, 'radius': 80},
                {'type': 'Enemy2', 'count': 2, 'speed_range': (3, 4),
                 'move_style': 'chain', 'chain_delay': 0.4, 'chain_spacing': 20},
            ]},
            {'wave_number': 3, 'enemy_patterns': [
                {'type': 'Enemy2', 'count': 2, 'speed_range': (4, 5),
                 'move_style': 'chain', 'chain_delay': 0.3, 'chain_spacing': 15},
                {'type': 'Enemy', 'count': 2, 'speed_range': (4, 5),
                 'move_style': 'chain', 'chain_delay': 0.3, 'chain_spacing': 15},
            ]},
            {'wave_number': 4, 'enemy_patterns': [
                {'type': 'Enemy2', 'count': 2, 'speed_range': (4, 5),
                 'move_style': 'chain', 'chain_delay': 0.25, 'chain_spacing': 10},
                {'type': 'Enemy', 'count': 2, 'speed_range': (5, 6)},
                {'type': 'Enemy3', 'count': 2, 'speed_range': (2, 3),
                 'move_style': 'circular', 'angular_speed': 0.3, 'radius': 90},
            ]},
            {'wave_number': 5, 'enemy_patterns': [
                {'type': 'Enemy', 'count': 2, 'speed_range': (2, 7),
                 'move_style': 'chain', 'chain_delay': 0.2, 'chain_spacing': 8},
                {'type': 'Enemy2', 'count': 2, 'speed_range': (2, 6),
                 'move_style': 'circular', 'angular_speed': 0.3, 'radius': 100},
                {'type': 'Enemy3', 'count': 2, 'speed_range': (2, 4),
                 'move_style': 'chain', 'chain_delay': 0.2, 'chain_spacing': 8},
            ]},
        ],
        'powerups': {
            'next_bomb_threshold': 66,
            'next_health_threshold': 151,
            'next_triple_threshold': 10,
            'next_missile_threshold': 45,
            'next_mega_health_threshold': 1,
            'next_five_flames_threshold': 73,
            'next_slow_threshold': 37,
            'next_double_score_threshold': 120,  
        },
        'boss': {
            'class': 'Boss3',
            'music': resource_path('assets/fx/boss1.mp3'),
        },
        'max_enemies': 5,
        'min_enemies': 10,
    },

4: {
        'background_image': 'assets/level4-bg.png',
        'background_music': 'assets/fx/bg-music4.mp3',
        'waves': [
            {'wave_number': 1, 'enemy_patterns': [
                {'type': 'Enemy2', 'count': 2, 'speed_range': (2, 3),
                 'move_style': 'chain', 'chain_delay': 0.5, 'chain_spacing': 25},
            ]},
            {'wave_number': 2, 'enemy_patterns': [
                {'type': 'Enemy3', 'count': 2, 'speed_range': (3, 4),
                 'move_style': 'circular', 'angular_speed': 0.25, 'radius': 80},
                {'type': 'Enemy2', 'count': 2, 'speed_range': (3, 4),
                 'move_style': 'chain', 'chain_delay': 0.4, 'chain_spacing': 20},
            ]},
            {'wave_number': 3, 'enemy_patterns': [
                {'type': 'Enemy2', 'count': 2, 'speed_range': (4, 5),
                 'move_style': 'chain', 'chain_delay': 0.3, 'chain_spacing': 15},
                {'type': 'Enemy', 'count': 2, 'speed_range': (4, 5),
                 'move_style': 'chain', 'chain_delay': 0.3, 'chain_spacing': 15},
            ]},
            {'wave_number': 4, 'enemy_patterns': [
                {'type': 'Enemy2', 'count': 2, 'speed_range': (4, 5),
                 'move_style': 'chain', 'chain_delay': 0.25, 'chain_spacing': 10},
                {'type': 'Enemy', 'count': 2, 'speed_range': (5, 6)},
                {'type': 'Enemy3', 'count': 2, 'speed_range': (2, 3),
                 'move_style': 'circular', 'angular_speed': 0.3, 'radius': 90},
            ]},
            {'wave_number': 5, 'enemy_patterns': [
                {'type': 'Enemy', 'count': 2, 'speed_range': (2, 7),
                 'move_style': 'chain', 'chain_delay': 0.2, 'chain_spacing': 8},
                {'type': 'Enemy2', 'count': 2, 'speed_range': (2, 6),
                 'move_style': 'circular', 'angular_speed': 0.3, 'radius': 100},
                {'type': 'Enemy3', 'count': 2, 'speed_range': (2, 4),
                 'move_style': 'chain', 'chain_delay': 0.2, 'chain_spacing': 8},
            ]},
        ],
        'powerups': {
            'next_bomb_threshold': 66,
            'next_health_threshold': 151,
            'next_triple_threshold': 10,
            'next_missile_threshold': 45,
            'next_mega_health_threshold': 1,
            'next_five_flames_threshold': 73,
            'next_slow_threshold': 37,
            'next_double_score_threshold': 150,
        },
        'boss': {
            'class': 'Boss4',
            'music': resource_path('assets/fx/boss1.mp3'),
        },
        'max_enemies': 5,
        'min_enemies': 10,
    },
    
}

# --------------------------------------------------
# Asset Loading and Utility Functions
# --------------------------------------------------


def screen_shake(screen, duration=150, intensity=4):
    """Creates a screen shake effect when player is hit"""
    original = screen.copy()
    start_time = pygame.time.get_ticks()
    while pygame.time.get_ticks() - start_time < duration:
        offset_x = random.randint(-intensity, intensity)
        offset_y = random.randint(-intensity, intensity)
        screen.blit(original, (offset_x, offset_y))
        pygame.display.flip()
        pygame.time.delay(10)
    screen.blit(original, (0, 0))
    pygame.display.flip()

# --------------------------------------------------
# High Score Handling
# --------------------------------------------------
HIGHSCORES_FILE = "highscores.json"

def load_high_scores():
    if os.path.exists(HIGHSCORES_FILE):
        with open(HIGHSCORES_FILE, "r") as f:
            try:
                scores = json.load(f)
            except json.JSONDecodeError:
                scores = []
    else:
        scores = []
    return scores

def save_high_scores(scores):
    with open(HIGHSCORES_FILE, "w") as f:
        json.dump(scores, f)

def update_high_scores(new_score, player_name="Player"):
    scores = load_high_scores()
    scores.append({"name": player_name, "score": new_score})
    scores = sorted(scores, key=lambda x: x["score"], reverse=True)[:10]
    save_high_scores(scores)
    return scores

def is_high_score(new_score):
    scores = load_high_scores()
    return len(scores) < 10 or new_score > scores[-1]["score"]

def render_text_with_outline(text, font, text_colour, outline_colour, outline_width=2):
    base_text = font.render(text, True, text_colour)
    size = (base_text.get_width() + outline_width * 2, base_text.get_height() + outline_width * 2)
    text_surface = pygame.Surface(size, pygame.SRCALPHA)
    for dx in range(-outline_width, outline_width + 1):
        for dy in range(-outline_width, outline_width + 1):
            if dx == 0 and dy == 0:
                continue
            pos = (dx + outline_width, dy + outline_width)
            text_surface.blit(font.render(text, True, outline_colour), pos)
    text_surface.blit(base_text, (outline_width, outline_width))
    return text_surface

# --------------------------------------------------
# Wave and Progress Drawing Helpers
# --------------------------------------------------
wave_message = ""
wave_message_end_time = 0
last_wave = 0

def check_wave_message(current_wave, progress):
    global wave_message, wave_message_end_time, last_wave
    now = pygame.time.get_ticks()
    if progress < 400:
        desired_wave = (progress // 100) + 1
    elif progress < 500:
        desired_wave = 5
    else:
        desired_wave = 6
    if desired_wave != last_wave:
        if desired_wave < 5:
            wave_message = f"Wave {desired_wave}"
        elif desired_wave == 5:
            wave_message = "Wave 5"
        else:
            wave_message = "Boss Battle"
        wave_message_end_time = now + 2000
        last_wave = desired_wave

def draw_wave_message(surface):
    if wave_message and pygame.time.get_ticks() < wave_message_end_time:
        font_large = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 90)
        text_colour = (255, 105, 180)
        text_surface = font_large.render(wave_message, True, text_colour)
        border_colour = (0, 0, 0)
        x, y = WIDTH // 2, HEIGHT // 2
        for dx, dy in [(-2, -2), (-2, 2), (2, -2), (2, 2), (-2, 0), (2, 0), (0, -2), (0, 2)]:
            border_surf = font_large.render(wave_message, True, border_colour)
            surface.blit(border_surf, border_surf.get_rect(center=(x + dx, y + dy)))
        surface.blit(text_surface, text_surface.get_rect(center=(x, y)))

def draw_progress_bar(surface, progress):
    bar_width = 8
    bar_height = HEIGHT - 20
    x = WIDTH - bar_width - 5
    y = 10
    pygame.draw.rect(surface, WHITE, (x, y, bar_width, bar_height), 1)
    filled_height = min(progress, 500) / 500.0 * bar_height
    pygame.draw.rect(surface, (144, 238, 144), (x, y + bar_height - filled_height, bar_width, filled_height))

def flash_transition(screen, frozen_bg, frozen_bg_y):
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.fill(WHITE)
    start_time = pygame.time.get_ticks()
    duration = 1000
    while pygame.time.get_ticks() - start_time < duration:
        elapsed = pygame.time.get_ticks() - start_time
        t = elapsed / duration
        alpha = int(510 * t) if t < 0.5 else int(510 * (1 - t))
        overlay.set_alpha(alpha)
        screen.blit(frozen_bg, (0, frozen_bg_y))
        screen.blit(overlay, (0, 0))
        pygame.display.flip()
        pygame.time.delay(10)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

# ------------------------------------------------------------------
# Helper functions for selecting enemy patterns by wave
# ------------------------------------------------------------------
def get_wave_pattern(level, wave_number):
    patterns = [p for wave in LEVELS[level]['waves'] if wave['wave_number'] == wave_number 
                for p in wave['enemy_patterns']]
    if patterns:
        return random.choice(patterns)
    else:
        return LEVELS[level]['waves'][0]['enemy_patterns'][0]

def get_wave_pattern_config(config, wave_number):
    patterns = [p for wave in config['waves'] if wave['wave_number'] == wave_number 
                for p in wave['enemy_patterns']]
    if patterns:
        return random.choice(patterns)
    else:
        return config['waves'][0]['enemy_patterns'][0]                

# --------------------------------------------------
# Slow and Bomb Effects
# --------------------------------------------------
def bomb_flash_effect(screen, duration=300, shake_intensity=8):
    background = screen.copy()
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.fill(WHITE)
    start_time = pygame.time.get_ticks()
    while pygame.time.get_ticks() - start_time < duration:
        elapsed = pygame.time.get_ticks() - start_time
        alpha = int(255 * (1 - elapsed / duration))
        overlay.set_alpha(alpha)
        offset_x = random.randint(-shake_intensity, shake_intensity)
        offset_y = random.randint(-shake_intensity, shake_intensity)
        screen.blit(background, (offset_x, offset_y))
        screen.blit(overlay, (offset_x, offset_y))
        pygame.display.flip()
        pygame.time.delay(10)

def activate_slow_effect():
    global SLOW_EFFECT_ACTIVE
    SLOW_EFFECT_ACTIVE = True
    for group in [enemies, enemy2_group, enemy3_group]:
        for enemy in group:
            if hasattr(enemy, 'speedy'):
                if not hasattr(enemy, 'original_speedy'):
                    enemy.original_speedy = enemy.speedy
                enemy.speedy = max(1, int(enemy.speedy * 0.2))
            if hasattr(enemy, 'angular_speed'):
                if not hasattr(enemy, 'original_angular_speed'):
                    enemy.original_angular_speed = enemy.angular_speed
                enemy.angular_speed *= 0.2
    pygame.time.set_timer(SLOW_EFFECT_END_EVENT, 4000)

def freeze_screen_effect(screen, duration=3000):
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.fill((173, 216, 230))
    overlay.set_alpha(10)
    start_time = pygame.time.get_ticks()
    while pygame.time.get_ticks() - start_time < duration:
        screen.blit(overlay, (0, 0))
        pygame.display.update()
        pygame.time.delay(30)

# --------------------------------------------------
# Helper: Enemy Spawning and Collision Helpers
# --------------------------------------------------
def spawn_enemy(pattern, **kwargs):
    if not isinstance(pattern, dict):
        raise ValueError("spawn_enemy supports only dictionary configurations")
    player = kwargs.get('player', None)
    game_level = kwargs.get('game_level', 1)
    
    # Scale difficulty based on level
    level_multiplier = 1 + (game_level - 1) * 0.2  # 20% increase per level
    
    enemy_type = pattern.get('type', 'Enemy')
    base_speed_range = pattern.get('speed_range', (2, 6))
    # Adjust speed range based on level
    speed_range = (
        int(base_speed_range[0] * level_multiplier),
        int(base_speed_range[1] * level_multiplier)
    )
    
    move_style = pattern.get('move_style', 'linear')
    
    if enemy_type == 'Enemy':
        enemy = Enemy()
        enemy.speedy = random.randrange(*speed_range)
        enemy.speedx = random.choice([-1, 1]) * level_multiplier
        # Add evasive movement chance based on level
        enemy.evasion_chance = min(0.3, 0.1 * level_multiplier)
        return enemy
    elif enemy_type == 'Enemy2':
        enemy = Enemy2()
        enemy.speedy = random.randrange(*speed_range)
        if move_style == 'circular':
            enemy.angular_speed = pattern.get('angular_speed', 0.1) * level_multiplier
            enemy.radius = pattern.get('radius', 60)
        enemy.health = int(10 * level_multiplier)  # Scale health with level
        return enemy
    elif enemy_type == 'Enemy3':
        enemy = Enemy3(player)
        enemy.speedy = random.randrange(*speed_range)
        enemy.speedx = random.choice([-1, 1]) * level_multiplier
        enemy.health = int(40 * level_multiplier)  # Scale health with level
        # Decrease shoot interval based on level
        enemy.shoot_interval = max(1000, 2000 - (game_level * 200))
        return enemy
    else:
        enemy = Enemy()
        enemy.speedy = random.randrange(*speed_range)
        enemy.speedx = random.choice([-1, 1]) * level_multiplier
        return enemy

def find_nearest_enemy(player):
    target = None
    min_dist = float('inf')
    for group in [enemies, enemy2_group, enemy3_group]:
        for enemy in group:
            dx = enemy.rect.centerx - player.rect.centerx
            dy = enemy.rect.centery - player.rect.centery
            dist = math.hypot(dx, dy)
            if dist < min_dist:
                min_dist = dist
                target = enemy
    return target

def find_nearest_enemy_from(pos):
    target = None
    min_dist = float('inf')
    for group in [enemies, enemy2_group, enemy3_group]:
        for enemy in group:
            dx = enemy.rect.centerx - pos[0]
            dy = enemy.rect.centery - pos[1]
            dist = math.hypot(dx, dy)
            if dist < min_dist:
                min_dist = dist
                target = enemy
    return target

# --------------------------------------------------
# Sprite Classes
# --------------------------------------------------
class PowerUpDisplay:
    def __init__(self):
        self.icon_size = 40
        self.padding = 10
        self.start_x = 10
        self.start_y = HEIGHT - 150

        # Load and scale icons
        self.triple_icon = pygame.image.load(resource_path("assets/triple-shot-powerup.png")).convert_alpha()
        self.triple_icon = pygame.transform.scale(self.triple_icon, (self.icon_size, self.icon_size))
        
        self.flames_icon = pygame.image.load(resource_path("assets/five-flames-shot-icon.png")).convert_alpha()
        self.flames_icon = pygame.transform.scale(self.flames_icon, (self.icon_size, self.icon_size))
        
        self.missile_icon = pygame.image.load(resource_path("assets/missile-powerup.png")).convert_alpha()
        self.missile_icon = pygame.transform.scale(self.missile_icon, (self.icon_size, self.icon_size))

        # Create glow surface for fade effects
        self.glow_surf = pygame.Surface((self.icon_size + 20, self.icon_size + 20), pygame.SRCALPHA)
        pygame.draw.circle(self.glow_surf, (255, 255, 255, 30), 
                         (self.icon_size // 2 + 10, self.icon_size // 2 + 10), 
                         self.icon_size // 2 + 10)

    def draw(self, surface, player):
        current_y = self.start_y
        
        # Draw Triple Shot status if active
        if player.triple_shot_active:
            self._draw_power_up(surface, self.triple_icon, current_y, 
                              player.triple_shot_ammo, 
                              max_value=200 if game_mode == "easy" else 75,
                              flash_threshold=10)
            current_y += self.icon_size + self.padding
        
        # Draw Flames status if active    
        if player.five_flames_shot_active:
            self._draw_power_up(surface, self.flames_icon, current_y,
                              player.five_flames_shot_ammo, 
                              max_value=90 if game_mode == "easy" else 55,
                              flash_threshold=10)
            current_y += self.icon_size + self.padding
            
        # Draw Missile count if any
        if player.homing_missile_ammo > 0:
            self._draw_power_up(surface, self.missile_icon, current_y,
                              player.homing_missile_ammo, max_value=3,
                              flash_threshold=1)

    def _draw_power_up(self, surface, icon, y, current_value, max_value, flash_threshold=5):
        # Draw glow effect for low ammo
        if current_value <= flash_threshold:
            glow_alpha = abs(math.sin(pygame.time.get_ticks() * 0.005)) * 255
            self.glow_surf.set_alpha(int(glow_alpha))
            surface.blit(self.glow_surf, (self.start_x - 10, y - 10))

        # Draw icon
        surface.blit(icon, (self.start_x, y))
        
        # Draw circular progress indicator
        radius = self.icon_size // 2
        center = (self.start_x + radius, y + radius)
        
        # Draw background circle
        pygame.draw.circle(surface, (50, 50, 50), center, radius + 2, 2)
        
        # Draw progress arc
        if current_value > 0:
            angle = (current_value / max_value) * 360
            self._draw_arc(surface, center, radius + 2, angle, LIGHT_BLUE)
        
        # Draw count/ammo number
        font = pygame.font.Font(resource_path("assets/Orbitron-SemiBold.ttf"), 20)
        count_text = font.render(str(current_value), True, LIGHT_BLUE)
        text_rect = count_text.get_rect(midleft=(self.start_x + self.icon_size + 10, y + self.icon_size // 2))
        surface.blit(count_text, text_rect)

    def _draw_arc(self, surface, center, radius, angle, color):
        if angle <= 0:
            return
        
        # Convert angle to radians and calculate end point
        rad = math.radians(angle - 90)  # -90 to start from top
        end_pos = (center[0] + radius * math.cos(rad),
                  center[1] + radius * math.sin(rad))
        
        # Draw arc using points
        points = []
        steps = int(max(angle / 6, 4))  # Adjust step size based on angle
        for i in range(steps + 1):
            current_angle = math.radians((angle * i / steps) - 90)
            point = (center[0] + radius * math.cos(current_angle),
                    center[1] + radius * math.sin(current_angle))
            points.append(point)
        
        if len(points) > 1:
            pygame.draw.lines(surface, color, False, points, 2)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image_default = pygame.image.load(resource_path("assets/myspaceship100.png")).convert_alpha()
        self.image_left = pygame.image.load(resource_path("assets/myspaceship100-left.png")).convert_alpha()
        self.image_right = pygame.image.load(resource_path("assets/myspaceship100-right.png")).convert_alpha()
        self.image = self.image_default
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 10))
        self.speed = 5
        self.health = 150 if game_mode == "normal" else 300
        self.triple_shot_active = False
        self.triple_shot_ammo = 0
        self.homing_missile_ammo = 0
        self.five_flames_shot_active = False
        self.five_flames_shot_ammo = 0
        self.mask = pygame.mask.from_surface(self.image)
        self.last_damage_time = 0
        self.damage_cooldown = 100  # Minimum time between damage in milliseconds
        self.last_shake_time = 0
        self.shake_cooldown = 1200  # 1.2 seconds between screen shakes

    def take_damage(self, amount, screen=None):
        now = pygame.time.get_ticks()
        if now - self.last_damage_time >= self.damage_cooldown:
            self.health -= amount
            player_damage_sound.play()
            
            # Only trigger screen shake if enough time has passed since last shake
            if screen and now - self.last_shake_time >= self.shake_cooldown:
                screen_shake(screen)
                self.last_shake_time = now
                
            self.last_damage_time = now
            # Reset combo when taking damage
            if hasattr(game, 'combo'):
                game.combo = 0
                game.combo_multiplier = 1

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and not keys[pygame.K_RIGHT]:
            self.image = self.image_left
            self.rect.x -= self.speed
        elif keys[pygame.K_RIGHT] and not keys[pygame.K_LEFT]:
            self.image = self.image_right
            self.rect.x += self.speed
        else:
            self.image = self.image_default
        if keys[pygame.K_UP]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN]:
            self.rect.y += self.speed
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

    def shoot(self):
        if self.five_flames_shot_active and self.five_flames_shot_ammo > 0:
            spread = FiveFlamesShot(self.rect.centerx, self.rect.top)
            spread.add_to_groups(all_sprites, bullets)
            self.five_flames_shot_ammo -= 1
            if self.five_flames_shot_ammo <= 0:
                self.five_flames_shot_active = False
            five_flames_shot_sound.play()
        elif self.triple_shot_active and self.triple_shot_ammo > 0:
            self.triple_shot_ammo -= 1
            b1 = TripleShotBullet(self.rect.centerx - 20, self.rect.top)
            b2 = TripleShotBullet(self.rect.centerx, self.rect.top)
            b3 = TripleShotBullet(self.rect.centerx + 20, self.rect.top)
            all_sprites.add(b1, b2, b3)
            bullets.add(b1, b2, b3)
            triple_shot_sound.play()
        else:
            b = Bullet(self.rect.centerx, self.rect.top)
            all_sprites.add(b)
            bullets.add(b)
            bullet_sound.play()

    def draw_health_bar(self, surface):
        bar_length = self.rect.width // 2
        bar_height = 5
        fill = (self.health / 150) * bar_length
        x = self.rect.right - bar_length
        y = self.rect.bottom - bar_height
        pygame.draw.rect(surface, (50, 50, 50), (x, y, bar_length, bar_height))
        pygame.draw.rect(surface, RED, (x, y, fill, bar_height))
        
        # Initialize PowerUpDisplay if not already created
        if not hasattr(self, 'power_up_display'):
            self.power_up_display = PowerUpDisplay()
        
        # Draw power-up status
        self.power_up_display.draw(surface, self)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/player-bullet.png")).convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))
        self.speedy = -10
    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom < 0:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image_default = pygame.image.load(resource_path("assets/baddy1.png")).convert_alpha()
        self.image_left = pygame.image.load(resource_path("assets/baddy1-left.png")).convert_alpha()
        self.image_right = pygame.image.load(resource_path("assets/baddy1-right.png")).convert_alpha()
        self.image = self.image_default
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.speedy = random.randrange(2, 6)
        self.speedx = random.randrange(-3, 3)
    def update(self):
        self.rect.y += self.speedy
        self.rect.x += self.speedx
        if self.speedx < 0:
            self.image = self.image_left
        elif self.speedx > 0:
            self.image = self.image_right
        else:
            self.image = self.image_default
        if self.rect.left < 0:
            self.rect.left = 0
            self.speedx = -self.speedx
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
            self.speedx = -self.speedx
        if self.rect.top > HEIGHT:
            self.rect.x = random.randrange(WIDTH - self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            self.speedy = random.randrange(2, 6)
            self.speedx = random.randrange(-3, 3)

class Enemy2(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/baddy2.png")).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.health = 10
        self.center = self.rect.center
        self.angle = 0
        self.radius = 60
        self.angular_speed = 0.1
        self.speedy = random.randrange(1, 3)
        self.speedx = 0
    def update(self):
        self.angle += self.angular_speed * slow_multiplier
        cx, cy = self.center
        cy += self.speedy * slow_multiplier
        self.center = (cx, cy)
        new_x = cx + self.radius * math.cos(self.angle) - self.rect.width / 2
        new_y = cy + self.radius * math.sin(self.angle) - self.rect.height / 2
        self.rect.x = new_x
        self.rect.y = new_y
        if self.rect.top > HEIGHT or self.rect.left < -25 or self.rect.right > WIDTH + 25:
            self.rect.x = random.randrange(WIDTH - self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            self.center = self.rect.center
            self.health = 10
    def draw_health_bar(self, surface):
        bar_length = self.rect.width
        bar_height = 3
        fill = (self.health / 10) * bar_length
        x = self.rect.x
        y = self.rect.y - bar_height - 2
        pygame.draw.rect(surface, (50,50,50), (x,y,bar_length,bar_height))
        pygame.draw.rect(surface, RED, (x,y,fill,bar_height))

class Enemy3(pygame.sprite.Sprite):
    def __init__(self, player):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/baddy3.png")).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.speedx = random.choice([-1, 1]) * random.randrange(1, 3)
        self.speedy = random.randrange(1, 3)
        self.health = 40
        self.player = player
        self.last_shot = pygame.time.get_ticks()
        self.shoot_interval = 2000
    def update(self):
        self.rect.x += int(self.speedx * slow_multiplier)
        self.rect.y += int(self.speedy * slow_multiplier)
        if self.rect.left < 0 or self.rect.right > WIDTH:
            self.speedx = -self.speedx
        if self.rect.top > HEIGHT:
            self.rect.y = random.randrange(-100, -40)
            self.rect.x = random.randrange(WIDTH - self.rect.width)
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_interval:
            self.last_shot = now
            if self.player:
                dx = self.player.rect.centerx - self.rect.centerx
                dy = self.player.rect.centery - self.rect.centery
                dist = math.hypot(dx, dy)
                if dist:
                    dx /= dist
                    dy /= dist
                    bullet = Enemy3Bullet(self.rect.centerx, self.rect.centery, dx, dy)
                    all_sprites.add(bullet)
                    enemy_bullets.add(bullet)
    def draw_health_bar(self, surface):
        bar_length = self.rect.width
        bar_height = 5
        fill = (self.health / 40) * bar_length
        x = self.rect.x
        y = self.rect.y - bar_height - 2
        pygame.draw.rect(surface, (50,50,50), (x, y, bar_length, bar_height))
        pygame.draw.rect(surface, RED, (x, y, fill, bar_height))

class Enemy3Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, dx, dy):
        super().__init__()
        diameter = 22
        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        centre = (diameter // 2, diameter // 2)
        
        # Define a five-pointed star for a more menacing shape
        num_points = 5
        outer_radius = diameter // 2
        inner_radius = int(outer_radius * 0.6)
        points = []
        for i in range(num_points * 2):
            angle = i * math.pi / num_points
            r = outer_radius if i % 2 == 0 else inner_radius
            x_point = centre[0] + r * math.cos(angle)
            y_point = centre[1] + r * math.sin(angle)
            points.append((x_point, y_point))
        
        # Fill the star with a bright, aggressive red
        star_colour = (255, 60, 0)
        pygame.draw.polygon(self.image, star_colour, points)
        
        # Add a solid outline for contrast
        pygame.draw.polygon(self.image, (80, 0, 0), points, 2)
        
        # Optional: add a glowing effect by drawing slightly larger star outlines with decreasing opacity
        for i in range(1, 4):
            glow_surface = pygame.Surface((diameter + i * 2, diameter + i * 2), pygame.SRCALPHA)
            glow_points = []
            for j in range(num_points * 2):
                angle = j * math.pi / num_points
                r = (outer_radius + i) if j % 2 == 0 else (inner_radius + i)
                x_point = (diameter // 2 + i) + r * math.cos(angle)
                y_point = (diameter // 2 + i) + r * math.sin(angle)
                glow_points.append((x_point, y_point))
            glow_alpha = 160 - i * 30
            glow_colour = (255, 40, 0, glow_alpha)
            pygame.draw.polygon(glow_surface, glow_colour, glow_points)
            self.image.blit(glow_surface, (-i, -i), special_flags=pygame.BLEND_RGBA_ADD)
        
        self.original_image = self.image.copy()  # Store for rotation and pulsing
        self.rect = self.image.get_rect(center=(x, y))
        self.angle = 0
        
        # Increase speed for a more threatening feel
        speed = 4.5
        self.vx = dx * speed
        self.vy = dy * speed
        
        # Retain pulsing effect (you can adjust or remove if preferred)
        self.pulse_counter = 0
        self.pulse_speed = 0.2
        self.pulse_magnitude = 0.15

    def update(self):
        # Update position
        self.rect.x += self.vx
        self.rect.y += self.vy
        
        # Update pulsing effect
        self.pulse_counter += self.pulse_speed
        pulse_scale = 1.0 + math.sin(self.pulse_counter) * self.pulse_magnitude
        
        # Scale the original image for pulsing
        scaled_size = (int(self.original_image.get_width() * pulse_scale),
                       int(self.original_image.get_height() * pulse_scale))
        self.image = pygame.transform.scale(self.original_image, scaled_size)
        
        # Apply rotation for an additional menacing effect
        self.angle += 5  # Rotate 5 degrees per frame
        self.image = pygame.transform.rotate(self.image, self.angle)
        
        # Update rect to maintain the centre position
        old_center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = old_center
        
        # Remove the bullet if it goes off screen
        if (self.rect.bottom < 0 or self.rect.top > HEIGHT or 
            self.rect.left > WIDTH or self.rect.right < 0):
            self.kill()

class Boss(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/boss1.png")).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.top = 10
        self.max_health = 1200
        if game_mode == "easy":
            self.max_health //= 2
        self.health = self.max_health
        self.base_x = self.rect.x
        self.ticker = 0
        self.amplitude = 80
        self.frequency = 0.04
        self.vy = 1.5
        self.direction = 1
        self.last_shot = pygame.time.get_ticks()
        self.shoot_interval = 800
        self.drop_thresholds = [0.5 * self.max_health]
    def update(self):
        self.ticker += 1
        offset = self.amplitude * math.sin(self.ticker * self.frequency)
        self.rect.x = self.base_x + offset
        self.rect.y += self.vy * self.direction
        if self.rect.top <= 10 or self.rect.bottom >= HEIGHT // 2:
            self.direction *= -1
        now = pygame.time.get_ticks()
        if now - self.last_shot >= self.shoot_interval:
            self.last_shot = now
            if self.health > 600:
                b1 = BossBullet(self.rect.center, -4, 6)
                b2 = BossBullet(self.rect.center, 0, 6)
                b3 = BossBullet(self.rect.center, 4, 6)
                boss_bullets.add(b1, b2, b3)
                all_sprites.add(b1, b2, b3)
            else:
                for angle in range(0, 360, 30):
                    vx = math.cos(math.radians(angle)) * 5
                    vy = math.sin(math.radians(angle)) * 5
                    bullet = BossBullet(self.rect.center, vx, vy)
                    boss_bullets.add(bullet)
                    all_sprites.add(bullet)
        for threshold in self.drop_thresholds[:]:
            if self.health <= threshold:
                drop_choice = random.choice([HealthPowerUp])
                drop_x = random.randrange(self.rect.left, self.rect.right)
                drop_y = self.rect.bottom + 10  # Slightly below the boss image.
                drop = drop_choice((drop_x, drop_y))
                all_sprites.add(drop)
                powerups.add(drop)
                print(f"Boss3 dropped a {drop_choice.__name__} at health {self.health}", flush=True)
                self.drop_thresholds.remove(threshold)
    def draw_health_bar(self, surface):
        bar_width = self.rect.width
        bar_height = 10
        x = self.rect.x
        y = self.rect.y - 15
        fill = (self.health / 1200) * bar_width
        pygame.draw.rect(surface, (50, 50, 50), (x, y, bar_width, bar_height))
        pygame.draw.rect(surface, GREEN, (x, y, fill, bar_height))

class BossBullet(pygame.sprite.Sprite):
    def __init__(self, pos, vx, vy):
        super().__init__()
        diameter = 14
        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        centre = (diameter // 2, diameter // 2)
        
        num_points = 12  # More points for an irregular shape
        outer_radius = diameter // 2
        inner_radius = int(outer_radius * 0.5)
        points = []
        for i in range(num_points):
            angle = i * (2 * math.pi / num_points)
            # Alternate between outer and inner radius
            r = outer_radius if i % 2 == 0 else inner_radius
            # Add a jagged offset for irregularity (0.15 is the jaggedness factor)
            offset = 0.15 * r * math.sin(3 * angle)
            r += offset
            x_point = centre[0] + r * math.cos(angle)
            y_point = centre[1] + r * math.sin(angle)
            points.append((x_point, y_point))
        
        # Fill the irregular polygon with a gold colour and add a dark outline
        fill_colour = (255, 215, 0)
        outline_colour = (200, 180, 0)
        pygame.draw.polygon(self.image, fill_colour, points)
        pygame.draw.polygon(self.image, outline_colour, points, 1)
        
        # Optional: add a subtle outer glow by drawing a slightly larger polygon with lower opacity
        glow_surface = pygame.Surface((diameter + 4, diameter + 4), pygame.SRCALPHA)
        glow_points = []
        glow_centre = ((diameter + 4) // 2, (diameter + 4) // 2)
        for i in range(num_points):
            angle = i * (2 * math.pi / num_points)
            r = outer_radius if i % 2 == 0 else inner_radius
            offset = 0.15 * r * math.sin(3 * angle)
            r += offset + 2  # Increase radius for the glow effect
            x_point = glow_centre[0] + r * math.cos(angle)
            y_point = glow_centre[1] + r * math.sin(angle)
            glow_points.append((x_point, y_point))
        glow_colour = (255, 215, 0, 80)  # Semi-transparent glow
        pygame.draw.polygon(glow_surface, glow_colour, glow_points)
        self.image.blit(glow_surface, (-2, -2), special_flags=pygame.BLEND_RGBA_ADD)
        
        self.rect = self.image.get_rect(center=pos)
        self.vx = vx
        self.vy = vy

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if self.rect.top > HEIGHT or self.rect.left > WIDTH or self.rect.right < 0:
            self.kill()

class Boss2(pygame.sprite.Sprite):
    def __init__(self, player):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/boss2.png")).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.center = (WIDTH // 2, 50)
        self.max_health = 1400
        if game_mode == "easy":
            self.max_health //= 2
        self.health = self.max_health
        self.drop_thresholds = [0.7 * self.max_health, 0.5 * self.max_health]
        self.player = player
        self.last_shot = pygame.time.get_ticks()
        self.shoot_interval = 1000
        self.num_projectiles = 12
    def update(self):
        now = pygame.time.get_ticks()
        self.rect.x = int(WIDTH / 2 + 150 * math.sin(now * 0.002))
        self.rect.y = int(50 + 100 * math.cos(now * 0.002))
        if now - self.last_shot >= self.shoot_interval:
            dx = self.player.rect.centerx - self.rect.centerx
            dy = self.player.rect.centery - self.rect.centery
            base_angle = math.degrees(math.atan2(dy, dx))
            if self.health > 0.7 * self.max_health:
                angles = [base_angle - 5, base_angle, base_angle + 5]
                for angle in angles:
                    proj = Boss2Projectile(self.rect.centerx, self.rect.centery, angle, speed=5)
                    all_sprites.add(proj)
                    boss_bullets.add(proj)
                self.last_shot = now
            elif 0.5 * self.max_health < self.health <= 0.7 * self.max_health:
                for i in range(self.num_projectiles):
                    angle = base_angle + i * (360 / self.num_projectiles)
                    proj = Boss2Projectile(self.rect.centerx, self.rect.centery, angle, speed=5)
                    all_sprites.add(proj)
                    boss_bullets.add(proj)
                self.last_shot = now
            else:
                if now - self.last_shot >= 2500:
                    self.last_shot = now
                    for _ in range(3):
                        proj = BossHomingMissile(self.rect.centerx, self.rect.centery, self.player, speed=4)
                        all_sprites.add(proj)
                        boss_bullets.add(proj)
        for threshold in self.drop_thresholds[:]:
            if self.health <= threshold:
                drop_choice = random.choice([HealthPowerUp, TripleShotPowerUp])  # Alternating power-ups
                drop_x = random.randrange(self.rect.left, self.rect.right)
                drop_y = self.rect.bottom + 10  # Slightly below the boss image.
                drop = drop_choice((drop_x, drop_y))
                all_sprites.add(drop)
                powerups.add(drop)
                print(f"Boss2 dropped a {drop_choice.__name__} at health {self.health}", flush=True)
                self.drop_thresholds.remove(threshold)
    def draw_health_bar(self, surface):
        bar_width = self.rect.width
        bar_height = 10
        x = self.rect.x
        y = self.rect.y - 15
        fill = (self.health / self.max_health) * bar_width
        pygame.draw.rect(surface, (50,50,50), (x, y, bar_width, bar_height))
        pygame.draw.rect(surface, BLUE, (x, y, fill, bar_height))

class Boss2Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, speed=5):
        super().__init__()
        diameter = 16  # Slightly larger for extra detail
        # Create a base surface to draw the projectile (using SRCALPHA for transparency)
        self.base_image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        centre = (diameter // 2, diameter // 2)
        
        # Define an irregular jagged star shape
        num_points = 10  # More points for a complex shape
        outer_radius = diameter // 2
        inner_radius = int(outer_radius * 0.5)
        points = []
        for i in range(num_points):
            theta = i * (2 * math.pi / num_points)
            # Alternate between outer and inner radii
            r = outer_radius if i % 2 == 0 else inner_radius
            # Add a jagged offset for irregularity
            offset = r * 0.2 * math.sin(5 * theta)
            r += offset
            x_point = centre[0] + r * math.cos(theta)
            y_point = centre[1] + r * math.sin(theta)
            points.append((x_point, y_point))
        
        # Fill the shape with a vibrant blue and add a dark outline for definition
        fill_color = (0, 150, 255)
        outline_color = (0, 100, 200)
        pygame.draw.polygon(self.base_image, fill_color, points)
        pygame.draw.polygon(self.base_image, outline_color, points, 2)
        
        # Create a subtle outer glow effect
        glow_surface = pygame.Surface((diameter + 4, diameter + 4), pygame.SRCALPHA)
        glow_centre = ((diameter + 4) // 2, (diameter + 4) // 2)
        glow_points = []
        for i in range(num_points):
            theta = i * (2 * math.pi / num_points)
            # Increase radii for the glow effect
            r = (outer_radius + 2) if i % 2 == 0 else (inner_radius + 2)
            offset = r * 0.2 * math.sin(5 * theta)
            r += offset
            x_point = glow_centre[0] + r * math.cos(theta)
            y_point = glow_centre[1] + r * math.sin(theta)
            glow_points.append((x_point, y_point))
        glow_color = (0, 150, 255, 80)  # Semi-transparent glow
        pygame.draw.polygon(glow_surface, glow_color, glow_points)
        # Blit the glow onto the base image using additive blending for a luminous effect
        self.base_image.blit(glow_surface, (-2, -2), special_flags=pygame.BLEND_RGBA_ADD)
        
        # Store the unrotated image
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(x, y))
        
        # Set movement speed and direction
        rad = math.radians(angle)
        self.vx = math.cos(rad) * speed
        self.vy = math.sin(rad) * speed
        
        # Rotation angle for continuous spinning effect
        self.rotation_angle = 0

    def update(self):
        # Update position based on velocity
        self.rect.x += self.vx
        self.rect.y += self.vy
        
        # Increment the rotation angle and rotate the base image
        self.rotation_angle = (self.rotation_angle + 5) % 360  # Rotate 5 degrees per frame
        self.image = pygame.transform.rotate(self.base_image, self.rotation_angle)
        # Maintain centre position after rotation
        self.rect = self.image.get_rect(center=self.rect.center)
        
        # Remove the projectile if it goes off-screen
        if (self.rect.right < 0 or self.rect.left > WIDTH or
            self.rect.bottom < 0 or self.rect.top > HEIGHT):
            self.kill()

class Boss3(pygame.sprite.Sprite):
    def __init__(self, player, offset=0):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/boss3.png")).convert_alpha()
        self.rect = self.image.get_rect()
        self.base_x = WIDTH // 2 + offset
        self.base_y = 50
        self.rect.center = (self.base_x, self.base_y)
        self.max_health = 1500
        if game_mode == "easy":
            self.max_health //= 2
        self.health = self.max_health
        self.player = player
        self.last_shot = pygame.time.get_ticks()
        self.shoot_interval = 1200
        self.phase = 1
        self.drop_thresholds = [0.7 * self.max_health, 0.5 * self.max_health, 0.3 * self.max_health]
        self.x_phase = random.uniform(0, 2 * math.pi)
        self.y_phase = random.uniform(0, 2 * math.pi)
        self.x_amplitude = random.uniform(140, 160)
        self.y_amplitude = random.uniform(90, 110)
        self.offset_update_interval = 300
        self.last_offset_update = pygame.time.get_ticks()
        self.x_offset_start = random.uniform(-20, 20)
        self.y_offset_start = random.uniform(-20, 20)
        self.x_offset_target = random.uniform(-20, 20)
        self.y_offset_target = random.uniform(-20, 20)
    def update(self):
        if self.health <= 0:
            self.kill()
            return
        now = pygame.time.get_ticks()
        t = (now - self.last_offset_update) / self.offset_update_interval
        if t >= 1.0:
            self.x_offset_start = self.x_offset_target
            self.y_offset_start = self.y_offset_target
            self.x_offset_target = random.uniform(-20, 20)
            self.y_offset_target = random.uniform(-20, 20)
            self.last_offset_update = now
            t = 0
        smooth_x_offset = self.x_offset_start + t * (self.x_offset_target - self.x_offset_start)
        smooth_y_offset = self.y_offset_start + t * (self.y_offset_target - self.y_offset_start)
        self.rect.x = int(self.base_x +
                        self.x_amplitude * math.sin(now * 0.002 + self.x_phase) +
                        smooth_x_offset)
        self.rect.y = int(self.base_y +
                        self.y_amplitude * math.cos(now * 0.002 + self.y_phase) +
                        smooth_y_offset)
        self.rect.x = max(0, min(self.rect.x, WIDTH - self.rect.width))
        self.rect.y = max(0, min(self.rect.y, HEIGHT - self.rect.height))
        if self.health < 750:
            self.phase = 2
        if now - self.last_shot >= self.shoot_interval:
            self.last_shot = now
            if self.phase == 1:
                dx = self.player.rect.centerx - self.rect.centerx
                dy = self.player.rect.centery - self.rect.centery
                base_angle = math.degrees(math.atan2(dy, dx))
                for angle_offset in (-10, 0, 10):
                    angle = base_angle + angle_offset
                    proj = Boss3Projectile(self.rect.centerx, self.rect.centery, angle, speed=5)
                    all_sprites.add(proj)
                    boss_bullets.add(proj)
            else:
                for angle in range(0, 360, 40):
                    proj = Boss3Projectile(self.rect.centerx, self.rect.centery, angle, speed=6)
                    all_sprites.add(proj)
                    boss_bullets.add(proj)
        for threshold in self.drop_thresholds[:]:
            if self.health <= threshold:
                drop_choice = random.choice([HealthPowerUp, TripleShotPowerUp])
                drop_x = random.randrange(self.rect.left, self.rect.right)
                drop_y = self.rect.bottom + 10  # Slightly below the boss image.
                drop = drop_choice((drop_x, drop_y))
                all_sprites.add(drop)
                powerups.add(drop)
                print(f"Boss3 dropped a {drop_choice.__name__} at health {self.health}", flush=True)
                self.drop_thresholds.remove(threshold)
    def draw_health_bar(self, surface):
        bar_width = self.rect.width
        bar_height = 10
        x = self.rect.x
        y = self.rect.y - 15
        fill = (self.health / self.max_health) * bar_width
        pygame.draw.rect(surface, (50, 50, 50), (x, y, bar_width, bar_height))
        colour = (255, 0, 0) if self.phase == 1 else (255, 165, 0)
        pygame.draw.rect(surface, colour, (x, y, fill, bar_height))

class Boss3Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, speed=5):
        super().__init__()
        diameter = 14
        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        centre = (diameter // 2, diameter // 2)
        for r in range(diameter // 2, 0, -1):
            alpha = int(255 * (r / (diameter / 2)))
            fraction = r / (diameter / 2)
            colour_value = int(255 - 63 * fraction)
            colour = (colour_value, colour_value, colour_value, alpha)
            pygame.draw.circle(self.image, colour, centre, r)
        self.rect = self.image.get_rect(center=(x, y))
        rad = math.radians(angle)
        self.vx = math.cos(rad) * speed
        self.vy = math.sin(rad) * speed
    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if (self.rect.right < 0 or self.rect.left > WIDTH or
            self.rect.bottom < 0 or self.rect.top > HEIGHT):
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, centre, num_particles=50):
        super().__init__()
        self.centre = centre
        self.particles = []
        for _ in range(num_particles):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            dx = math.cos(angle) * speed
            dy = math.sin(angle) * speed
            lifetime = random.randint(20, 40)
            self.particles.append([list(centre), [dx, dy], lifetime])
        self.image = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
    def update(self):
        self.image.fill((0, 0, 0, 0))
        for particle in self.particles:
            pos, vel, lifetime = particle
            pos[0] += vel[0]
            pos[1] += vel[1]
            lifetime -= 1
            particle[2] = lifetime
            alpha = max(0, int(255 * (lifetime / 40)))
            pygame.draw.circle(self.image, (255, 128, 0, alpha), (int(pos[0]), int(pos[1])), 3)
        self.particles = [p for p in self.particles if p[2] > 0]
        if not self.particles:
            self.kill()

class Boss4(pygame.sprite.Sprite):
    def __init__(self, player):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/boss4.png")).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.center = (WIDTH // 2, 50)
        self.max_health = 1400
        if game_mode == "easy":
            self.max_health //= 2
        self.health = self.max_health
        self.drop_thresholds = [0.7 * self.max_health, 0.5 * self.max_health]
        self.player = player
        self.last_shot = pygame.time.get_ticks()
        self.shoot_interval = 1000
        self.num_projectiles = 12
    def update(self):
        now = pygame.time.get_ticks()
        self.rect.x = int(WIDTH / 2 + 150 * math.sin(now * 0.002))
        self.rect.y = int(50 + 100 * math.cos(now * 0.002))
        if now - self.last_shot >= self.shoot_interval:
            dx = self.player.rect.centerx - self.rect.centerx
            dy = self.player.rect.centery - self.rect.centery
            base_angle = math.degrees(math.atan2(dy, dx))
            if self.health > 0.7 * self.max_health:
                angles = [base_angle - 5, base_angle, base_angle + 5]
                for angle in angles:
                    proj = Boss4Projectile(self.rect.centerx, self.rect.centery, angle, speed=5)
                    all_sprites.add(proj)
                    boss_bullets.add(proj)
                self.last_shot = now
            elif 0.5 * self.max_health < self.health <= 0.7 * self.max_health:
                for i in range(self.num_projectiles):
                    angle = base_angle + i * (360 / self.num_projectiles)
                    proj = Boss4Projectile(self.rect.centerx, self.rect.centery, angle, speed=5)
                    all_sprites.add(proj)
                    boss_bullets.add(proj)
                self.last_shot = now
            else:
                if now - self.last_shot >= 2500:
                    self.last_shot = now
                    for _ in range(3):
                        proj = BossHomingMissile(self.rect.centerx, self.rect.centery, self.player, speed=1)
                        all_sprites.add(proj)
                        boss_bullets.add(proj)
        for threshold in self.drop_thresholds[:]:
            if self.health <= threshold:
                drop_choice = random.choice([HealthPowerUp, TripleShotPowerUp])  # Alternating power-ups
                drop_x = random.randrange(self.rect.left, self.rect.right)
                drop_y = self.rect.bottom + 10  # Slightly below the boss image.
                drop = drop_choice((drop_x, drop_y))
                all_sprites.add(drop)
                powerups.add(drop)
                print(f"Boss4 dropped a {drop_choice.__name__} at health {self.health}", flush=True)
                self.drop_thresholds.remove(threshold)
    def draw_health_bar(self, surface):
        bar_width = self.rect.width
        bar_height = 10
        x = self.rect.x
        y = self.rect.y - 15
        fill = (self.health / self.max_health) * bar_width
        pygame.draw.rect(surface, (50,50,50), (x, y, bar_width, bar_height))
        pygame.draw.rect(surface, BLUE, (x, y, fill, bar_height))

class Boss4Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, speed=5):
        super().__init__()
        diameter = 12
        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        centre = (diameter // 2, diameter // 2)
        for r in range(diameter // 2, 0, -1):
            alpha = int(255 * (r / (diameter / 2)))
            colour = (0, int(191 * (r / (diameter / 2))), 255, alpha)
            pygame.draw.circle(self.image, colour, centre, r)
        self.rect = self.image.get_rect(center=(x, y))
        rad = math.radians(angle)
        self.vx = math.cos(rad) * speed
        self.vy = math.sin(rad) * speed
    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if (self.rect.right < 0 or self.rect.left > WIDTH or
            self.rect.bottom < 0 or self.rect.top > HEIGHT):
            self.kill()

# Power-up classes
class BombPowerUp(pygame.sprite.Sprite):
    def __init__(self, pos, speedy=3):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/bomb-powerup.png")).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.mask = pygame.mask.from_surface(self.image)
        self.speedy = speedy
        self.start_x = self.rect.x
        self.amplitude = 30
        self.frequency = 0.15
        self.ticker = random.random() * 100  # Random start phase
        
    def update(self):
        self.ticker += 1
        self.rect.y += self.speedy
        offset = self.amplitude * math.cos(self.ticker * self.frequency)  # Using cos for variety
        self.rect.x = self.start_x + offset
        if self.rect.top > HEIGHT:
            self.kill()

class SlowPowerUp(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/slow-powerup.png")).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.speedy = 3
        self.start_x = self.rect.x
        self.amplitude = 50
        self.frequency = 0.1
        self.ticker = random.random() * 100  # Random start phase
    
    def update(self):
        self.ticker += 1
        self.rect.y += self.speedy
        # Using a triangular wave pattern for variety
        offset = self.amplitude * (abs((self.ticker * self.frequency % 4) - 2) - 1)
        self.rect.x = self.start_x + offset
        if self.rect.top > HEIGHT:
            self.kill()

class HealthPowerUp(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/health-powerup.png")).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.start_x = self.rect.x
        self.amplitude = 40
        self.frequency = 0.2
        self.ticker = 0
    def update(self):
        self.ticker += 1
        self.rect.y += 2
        offset = self.amplitude * math.sin(self.ticker * self.frequency)
        self.rect.x = self.start_x + offset
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.top > HEIGHT:
            self.kill()

class MegaHealthPowerUp(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/mega-health.png")).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
    def update(self):
        self.rect.y += 2
        if self.rect.top > HEIGHT:
            self.kill()

class TripleShotPowerUp(pygame.sprite.Sprite):
    def __init__(self, pos, speedy=2, amplitude=20, frequency=0.1):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/triple-shot-powerup.png")).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.mask = pygame.mask.from_surface(self.image)
        self.speedy = speedy               # Vertical speed
        self.start_x = self.rect.x         # Starting horizontal position
        self.amplitude = amplitude         # Oscillation amplitude (controls how far left/right it moves)
        self.frequency = frequency         # Oscillation frequency (controls the speed of horizontal movement)
        self.ticker = random.random() * 100  # Random start phase for variation
        
    def update(self):
        self.ticker += 1
        self.rect.y += self.speedy
        # Calculate horizontal offset using a sine wave
        offset = self.amplitude * math.sin(self.ticker * self.frequency)
        self.rect.x = self.start_x + offset
        if self.rect.top > HEIGHT:
            self.kill()

class TripleShotBullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/triple-player-bullet.png")).convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))
        self.speedy = -10
    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom < 0:
            self.kill()

class MissilePowerUp(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/missile-powerup.png")).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.mask = pygame.mask.from_surface(self.image)
        self.speedy = 2
        self.start_x = self.rect.x
        self.amplitude = 45
        self.frequency = 0.1  # Reduced frequency for smoother oscillation
        self.ticker = random.random() * 100  # Random start phase
    
    def update(self):
        self.ticker += 1
        self.rect.y += self.speedy
        # Smooth oscillation left and right using sine directly
        offset = self.amplitude * math.sin(self.ticker * self.frequency)
        self.rect.x = self.start_x + offset
        if self.rect.top > HEIGHT:
            self.kill()

class FiveFlamesShotPowerUp(pygame.sprite.Sprite):
    def __init__(self, pos, speedy=4, amplitude=40, frequency=0.2):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/five-flames-shot-icon.png")).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.speedy = speedy               # Vertical speed
        self.start_x = self.rect.x         # Starting horizontal position
        self.amplitude = amplitude         # Horizontal oscillation amplitude
        self.frequency = frequency         # Oscillation frequency
        self.ticker = 0                    # Time tracker for oscillation
        
    def update(self):
        self.ticker += 1
        # Move vertically at the defined speed
        self.rect.y += self.speedy
        
        # Calculate horizontal offset using a sine wave
        offset = self.amplitude * math.sin(self.ticker * self.frequency)
        self.rect.x = self.start_x + offset
        
        # Optional: clamp the power-up to the screen boundaries
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        
        # Kill the sprite if it goes off the bottom of the screen
        if self.rect.top > HEIGHT:
            self.kill()

class DoubleScorePowerUp(pygame.sprite.Sprite):
    def __init__(self, pos, speedy=6, amplitude=35, frequency=0.1):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/double-score-icon.png")).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.speedy = speedy
        self.start_x = self.rect.x
        self.amplitude = amplitude
        self.frequency = frequency
        self.ticker = random.random() * 100  # Random start phase
        
    def update(self):
        self.ticker += 1
        self.rect.y += self.speedy
        # Smooth left-to-right oscillation using sine directly (no multiplier)
        offset = self.amplitude * math.sin(self.ticker * self.frequency)
        self.rect.x = self.start_x + offset
        if self.rect.top > HEIGHT:
            self.kill()

# Homing missile classes
class HomingMissile(pygame.sprite.Sprite):
    def __init__(self, x, y, target):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/missile.png")).convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))
        self.target = target
        self.speed = 4
    def update(self):
        if self.rect.bottom < 0:
            self.kill()
            return
        if not (self.target and self.target.alive()):
            self.target = find_nearest_enemy_from(self.rect.center)
            if not self.target:
                self.rect.y -= self.speed
                if (self.rect.bottom < 0 or self.rect.top > HEIGHT or 
                    self.rect.left > WIDTH or self.rect.right < 0):
                    self.kill()
                return
        dx = self.target.rect.centerx - self.rect.centerx
        dy = self.target.rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist:
            dx /= dist
            dy /= dist
            self.rect.x += dx * self.speed
            self.rect.y += dy * self.speed
        if pygame.sprite.collide_rect(self, self.target):
            if isinstance(self.target, (Boss, Boss2, Boss3, Boss4)):
                self.target.health -= 45
                explosion = Explosion(self.rect.center)
                all_sprites.add(explosion)
                self.kill()
            else:
                explosion = Explosion(self.rect.center)
                all_sprites.add(explosion)
                self.explode()
                if self.target and pygame.sprite.collide_rect(self, self.target):
                    self.target.kill()
                self.kill()
        if (self.rect.bottom < 0 or self.rect.top > HEIGHT or 
            self.rect.left > WIDTH or self.rect.right < 0):
            self.kill()
    def explode(self):
        explosion = Explosion(self.rect.center)
        all_sprites.add(explosion)
        explosion_radius = 75
        enemy_list = []
        for group in [enemies, enemy2_group, enemy3_group]:
            enemy_list.extend(group.sprites())
        enemy_list.sort(key=lambda enemy: math.hypot(enemy.rect.centerx - self.rect.centerx,
                                                     enemy.rect.centery - self.rect.centery))
        kill_count = 0
        for enemy in enemy_list:
            if kill_count >= 5:
                break
            dx = enemy.rect.centerx - self.rect.centerx
            dy = enemy.rect.centery - self.rect.centery
            if math.hypot(dx, dy) <= explosion_radius:
                global overall_score
                overall_score += 5
                explosion_small = Explosion(enemy.rect.center)
                all_sprites.add(explosion_small)
                enemy.kill()
                kill_count += 1
        self.kill()

class BossHomingMissile(pygame.sprite.Sprite):
    def __init__(self, x, y, target, speed=6):  # Increased speed from 3 to 6
        super().__init__()
        boss_missile_path = resource_path("assets/boss-missile.png")
        if os.path.exists(boss_missile_path):
            self.image = pygame.image.load(boss_missile_path).convert_alpha()
        else:
            self.image = pygame.image.load(resource_path("assets/missile.png")).convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))
        self.target = target
        self.speed = speed
    def update(self):
        if (self.rect.bottom < 0 or self.rect.top > HEIGHT or 
            self.rect.left > WIDTH or self.rect.right < 0):
            self.kill()
            return
        if not (self.target and self.target.alive()):
            self.kill()
            return
        dx = self.target.rect.centerx - self.rect.centerx
        dy = self.target.rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist:
            dx /= dist
            dy /= dist
            self.rect.x += dx * self.speed
            self.rect.y += dy * self.speed
        if pygame.sprite.collide_rect(self, self.target):
            self.target.health -= 10
            explosion = Explosion(self.rect.center)
            all_sprites.add(explosion)
            self.kill()

class PlayerHomingMissile(pygame.sprite.Sprite):
    def __init__(self, x, y, target, speed=4):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/missile.png")).convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))
        self.target = target
        self.speed = speed
    def update(self):
        if self.rect.bottom < 0:
            self.kill()
            return
        if not (self.target and self.target.alive()):
            self.target = find_nearest_enemy_from(self.rect.center)
            if not self.target:
                self.rect.y -= self.speed
                if (self.rect.bottom < 0 or self.rect.top > HEIGHT or 
                    self.rect.left > WIDTH or self.rect.right < 0):
                    self.kill()
                return
        dx = self.target.rect.centerx - self.rect.centerx
        dy = self.target.rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist:
            dx /= dist
            dy /= dist
            self.rect.x += dx * self.speed
            self.rect.y += dy * self.speed
        if pygame.sprite.collide_rect(self, self.target):
            if isinstance(self.target, (Boss, Boss2, Boss3, Boss4)):
                self.target.health -= 15
                explosion = Explosion(self.rect.center)
                all_sprites.add(explosion)
                self.kill()
            else:
                explosion = Explosion(self.rect.center)
                all_sprites.add(explosion)
                self.explode()
                if self.target and pygame.sprite.collide_rect(self, self.target):
                    self.target.kill()
                self.kill()
        if (self.rect.bottom < 0 or self.rect.top > HEIGHT or 
            self.rect.left > WIDTH or self.rect.right < 0):
            self.kill()
    def explode(self):
        explosion = Explosion(self.rect.center)
        all_sprites.add(explosion)
        explosion_radius = 75
        enemy_list = []
        for group in [enemies, enemy2_group, enemy3_group]:
            enemy_list.extend(group.sprites())
        enemy_list.sort(key=lambda enemy: math.hypot(enemy.rect.centerx - self.rect.centerx,
                                                     enemy.rect.centery - self.rect.centery))
        kill_count = 0
        for enemy in enemy_list:
            if kill_count >= 5:
                break
            dx = enemy.rect.centerx - self.rect.centerx
            dy = enemy.rect.centery - self.rect.centery
            if math.hypot(dx, dy) <= explosion_radius:
                global overall_score
                overall_score += 5
                explosion_small = Explosion(enemy.rect.center)
                all_sprites.add(explosion_small)
                enemy.kill()
                kill_count += 1
        self.kill()

# Five Flames Shot classes
class FiveFlamesShotBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        super().__init__()
        self.image = pygame.image.load(resource_path("assets/five-flames-shot.png")).convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))
        self.angle = math.radians(angle)
        self.speed = 8
    def update(self):
        self.rect.x += math.sin(self.angle) * self.speed
        self.rect.y -= math.cos(self.angle) * self.speed
        if self.rect.bottom < 0 or self.rect.left < 0 or self.rect.right > WIDTH:
            self.kill()

class FiveFlamesShot:
    def __init__(self, x, y):
        angles = [-30, -15, 0, 15, 30]
        self.bullets = [FiveFlamesShotBullet(x, y, angle) for angle in angles]
    def add_to_groups(self, all_sprites, bullets_group):
        for bullet in self.bullets:
            all_sprites.add(bullet)
            bullets_group.add(bullet)

# --------------------------------------------------
# Helper functions for safe enemy spawning
# --------------------------------------------------
def safe_spawn(enemy, player, min_distance=80, max_attempts=10):
    attempts = 0
    while attempts < max_attempts and math.hypot(
            enemy.rect.centerx - player.rect.centerx,
            enemy.rect.centery - player.rect.centery) < min_distance:
        enemy.rect.x = random.randrange(0, WIDTH - enemy.rect.width)
        enemy.rect.y = random.randrange(-100, -40)  # Adjust spawn range as needed
        attempts += 1
    return enemy    

# --------------------------------------------------
# Helper functions for high score input and game screens
# --------------------------------------------------
def get_player_name(screen):
    name = ""
    active = True
    clip = VideoFileClip(resource_path("assets/high-score-bg-video.mp4")).resized((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 30)
    prompt_lines = ["New High Score Achieved!", "Enter your name:"]
    line_spacing = 10
    start_time = pygame.time.get_ticks()
    while active:
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    active = False
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                else:
                    if len(name) < 14:
                        name += event.unicode
            elif event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
        current_time = (pygame.time.get_ticks() - start_time) / 1000.0
        frame = clip.get_frame(current_time % clip.duration)
        bg = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        screen.blit(bg, (0, 0))
        total_prompt_height = sum(font.render(line, True, WHITE).get_height() + line_spacing for line in prompt_lines)
        start_y = HEIGHT // 2 - total_prompt_height
        for line in prompt_lines:
            surface = render_text_with_outline(line, font, WHITE, BLACK, outline_width=2)
            rect = surface.get_rect(center=(WIDTH // 2, start_y + surface.get_height() // 2))
            screen.blit(surface, rect)
            start_y += surface.get_height() + line_spacing
        name_surface = render_text_with_outline(name, font, WHITE, BLACK, outline_width=2)
        name_rect = name_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
        screen.blit(name_surface, name_rect)
        pygame.display.flip()
        clock.tick(30)
    return name if name else "Player"

def handle_high_score(screen, score):
    if game_mode != "normal":
        return
    if is_high_score(score):
        bg = pygame.image.load(resource_path("assets/high-score-bg.png")).convert()
        bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
        screen.blit(bg, (0, 0))
        pygame.mixer.music.load(resource_path("assets/fx/high-score-music.mp3"))
        pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
        pygame.mixer.music.play(-1)
        font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 30)
        message_surface = render_text_with_outline("New High Score Achieved!", font, WHITE, BLACK, outline_width=3)
        message_rect = message_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100))
        screen.blit(message_surface, message_rect)
        pygame.display.flip()
        pygame.time.delay(2000)
        player_name = get_player_name(screen)
        update_high_scores(score, player_name)

def show_leaderboard(screen):
    bg = pygame.image.load(resource_path("assets/high-score-bg.png")).convert()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
    screen.blit(bg, (0, 0))
    title_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 50)
    entry_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 30)
    title_surface = render_text_with_outline("High Scores", title_font, WHITE, BLACK, outline_width=2)
    title_rect = title_surface.get_rect(center=(WIDTH // 2, 80))
    screen.blit(title_surface, title_rect)
    scores = load_high_scores()
    for i, entry in enumerate(scores):
        entry_text = f"{i+1}. {entry['name']} - {entry['score']}"
        entry_surface = render_text_with_outline(entry_text, entry_font, WHITE, BLACK, outline_width=2)
        entry_rect = entry_surface.get_rect(center=(WIDTH // 2, 150 + i * 40))
        screen.blit(entry_surface, entry_rect)
    pygame.display.flip()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                waiting = False
            elif event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

def pause_game(screen):
    local_clock = pygame.time.Clock()
    pause_bg = pygame.image.load(resource_path("assets/pause-screen-bg.png")).convert()
    pause_bg = pygame.transform.scale(pause_bg, (WIDTH, HEIGHT))
    pause_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 50)
    pause_text = pause_font.render("Paused", True, WHITE)
    paused = True
    while paused:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_p:
                paused = False
        screen.blit(pause_bg, (0, 0))
        screen.blit(pause_text, pause_text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        pygame.display.flip()
        local_clock.tick(FPS)

def confirm_quit(screen):
    local_clock = pygame.time.Clock()
    quit_bg = pygame.image.load(resource_path("assets/quit-screen-bg.png")).convert()
    quit_bg = pygame.transform.scale(quit_bg, (WIDTH, HEIGHT))
    font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 28)
    prompt = "Quit game? Y or N"
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_y:
                    waiting = False
                    return True
                elif event.key == pygame.K_n:
                    waiting = False
                    return False
        screen.blit(quit_bg, (0, 0))
        text_surface = font.render(prompt, True, WHITE)
        text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(text_surface, text_rect)
        pygame.display.flip()  # Add this line to update the display
        local_clock.tick(FPS)

def show_game_over_screen(final_score):
    clip = VideoFileClip(resource_path("assets/game-over.mp4")).resized((WIDTH, HEIGHT))
    pygame.mixer.music.load(resource_path("assets/fx/game-over-music.mp3"))
    pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
    pygame.mixer.music.play(-1)
    font_large = pygame.font.SysFont("Orbitron-SemiBold.ttf", 30)
    font_small = pygame.font.SysFont("Orbitron-SemiBold.ttf", 20)
    game_over_text = font_large.render("Game Over!", True, WHITE)
    score_text = font_large.render("Score: " + str(final_score), True, WHITE)
    prompt_text = font_small.render("Game Over - Play again? Y / N", True, WHITE)
    if is_high_score(final_score):
        hs_font = pygame.font.SysFont("Orbitron-ExtraBold.ttf", 50)
        high_score_text = hs_font.render("New High Score Achieved!", True, WHITE)
    else:
        high_score_text = None
    start_time = pygame.time.get_ticks()
    waiting = True
    while waiting:
        current_time = (pygame.time.get_ticks() - start_time) / 1000.0
        frame = clip.get_frame(current_time % clip.duration)
        frame_surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        screen.blit(frame_surface, (0, 0))
        screen.blit(game_over_text, game_over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
        screen.blit(score_text, score_text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        screen.blit(prompt_text, prompt_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))
        if high_score_text:
            screen.blit(high_score_text, high_score_text.get_rect(center=(WIDTH // 2, HEIGHT - 30)))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                waiting = False
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_y:
                    waiting = False
                    return True
                elif event.key == pygame.K_n:
                    waiting = False
                    return False
        pygame.time.Clock().tick(FPS)

def show_continue_screen(screen):
    pygame.mixer.music.load(resource_path("assets/fx/continue-screen-music.mp3"))
    pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
    pygame.mixer.music.play(-1)
    clip = VideoFileClip(resource_path("assets/continue-screen.mp4")).resized((WIDTH, HEIGHT))
    font = pygame.font.SysFont("Orbitron-SemiBold.ttf", 25)
    prompt_text = font.render("Continue to next level? Y / N", True, WHITE)
    start_time = pygame.time.get_ticks()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_y:
                    return True
                elif event.key == pygame.K_n:
                    return False
        current_time = (pygame.time.get_ticks() - start_time) / 1000.0
        frame = clip.get_frame(current_time % clip.duration)
        frame_surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        screen.blit(frame_surface, (0, 0))
        screen.blit(prompt_text, prompt_text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        pygame.display.flip()
        pygame.time.Clock().tick(FPS)

def show_continue_screen2(screen):
    clip = VideoFileClip(resource_path("assets/continue-screen2.mp4")).resized((WIDTH, HEIGHT))
    pygame.mixer.music.load(resource_path("assets/fx/continue-screen-music.mp3"))
    pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
    pygame.mixer.music.play(-1)
    font = pygame.font.SysFont("Orbitron-SemiBold.ttf", 25)
    prompt_text = font.render("Continue to next level? Y / N", True, WHITE)
    start_time = pygame.time.get_ticks()
    waiting = True
    while waiting:
        current_time = (pygame.time.get_ticks() - start_time) / 1000.0
        frame = clip.get_frame(current_time % clip.duration)
        frame_surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        screen.blit(frame_surface, (0, 0))
        screen.blit(prompt_text, prompt_text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                waiting = False
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_y:
                    waiting = False
                    return True
                elif event.key == pygame.K_n:
                    waiting = False
                    return False
        pygame.time.Clock().tick(FPS)

# --------------------------------------------------
# Boss Battle Function
# --------------------------------------------------
def run_boss_battle(score, player, bg_image, bg_y, boss_class, boss_music_file):
    global all_sprites, enemies, enemy2_group, enemy3_group, powerups, enemy_bullets, boss_bullets, overall_score
    frozen_bg = bg_image.copy()
    frozen_bg_y = bg_y
    pygame.mixer.music.load(resource_path(boss_music_file))
    pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
    pygame.mixer.music.play(-1)
    for group in [enemies, enemy2_group, enemy3_group, powerups, enemy_bullets]:
        for sprite in group:
            sprite.kill()
    bosses = []
    if boss_class == Boss3:
        # Spawn two Boss3 instances with horizontal offsets.
        boss1 = boss_class(player, offset=-100)
        boss2 = boss_class(player, offset=100)
        all_sprites.add(boss1, boss2)
        bosses = [boss1, boss2]
    elif boss_class in (Boss2, Boss4):  # Both require the player parameter
        boss = boss_class(player)
        all_sprites.add(boss)
        bosses = [boss]
    else:
        boss = boss_class()  # Default case if no player is needed.
        all_sprites.add(boss)
        bosses = [boss]
    boss_bullets.empty()
    boss_battle_running = True
    clock = pygame.time.Clock()
    while boss_battle_running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    player.shoot()
                elif event.key == pygame.K_m and player.homing_missile_ammo > 0:
                    missile = HomingMissile(player.rect.centerx, player.rect.top, bosses[0])
                    all_sprites.add(missile)
                    player.homing_missile_ammo -= 1
            elif event.type == SLOW_EFFECT_END_EVENT:
                for group in [enemies, enemy2_group, enemy3_group]:
                    for enemy in group:
                        if hasattr(enemy, "original_speedy"):
                            enemy.speedy = enemy.original_speedy
                            del enemy.original_speedy
                        if hasattr(enemy, "original_angular_speed"):
                            enemy.angular_speed = enemy.original_angular_speed
                            del enemy.original_angular_speed
                global SLOW_EFFECT_ACTIVE
                SLOW_EFFECT_ACTIVE = False
                pygame.time.set_timer(SLOW_EFFECT_END_EVENT, 0)
            elif event.type == DOUBLE_SCORE_END_EVENT:
                global score_multiplier, DOUBLE_SCORE_ACTIVE
                score_multiplier = 1.0
                DOUBLE_SCORE_ACTIVE = False
                print("Double Score deactivated! Multiplier reset to:", score_multiplier)  # Debug print
                pygame.time.set_timer(DOUBLE_SCORE_END_EVENT, 0)
        all_sprites.update()
        for boss in [b for b in bosses if b.alive()]:
            for bullet in pygame.sprite.spritecollide(boss, bullets, True):
                boss.health -= 5
                bullet.kill()
        powerup_hits = pygame.sprite.spritecollide(player, powerups, True, pygame.sprite.collide_mask)
        if powerup_hits:
            for powerup in powerup_hits:
                if isinstance(powerup, BombPowerUp):
                    bomb_channel.play(bomb_explosion_sound)
                    for boss in bosses:
                        boss.health -= 20
                    explosion = Explosion(player.rect.center)
                    all_sprites.add(explosion)
                elif isinstance(powerup, SlowPowerUp):
                    slow_powerup_sound.play()
                    for bullet in boss_bullets:
                        bullet.speed *= 0.5
                elif isinstance(powerup, HealthPowerUp):
                    powerup_sound.play()
                    player.health = min(200, player.health + 50)
                elif isinstance(powerup, MegaHealthPowerUp):
                    powerup_sound.play()
                    player.health = min(200, player.health + 150)
                elif isinstance(powerup, TripleShotPowerUp):
                    powerup_sound.play()
                    player.triple_shot_active = True
                    player.triple_shot_ammo = 100
                elif isinstance(powerup, MissilePowerUp):
                    powerup_sound.play()
                    if player.homing_missile_ammo < 3:
                        player.homing_missile_ammo += 1
                elif isinstance(powerup, FiveFlamesShotPowerUp):
                    powerup_sound.play()
                    player.five_flames_shot_active = True
                    player.five_flames_shot_ammo = 45
                elif isinstance(powerup, DoubleScorePowerUp):
                    powerup_sound.play()
                    score_multiplier = 2.0
                    DOUBLE_SCORE_ACTIVE = True
                    print("Double Score activated! Multiplier set to:", score_multiplier)  # Debug print
                    pygame.time.set_timer(DOUBLE_SCORE_END_EVENT, 10000)  # 10 seconds
                else:
                    powerup_sound.play()
        collisions = pygame.sprite.spritecollide(player, boss_bullets, True)
        for bullet in collisions:
            if game_mode == "normal":
                player.take_damage(7, screen)
            else:
                player.take_damage(2, screen)
        collisions = pygame.sprite.spritecollide(player, enemy_bullets, True)
        for bullet in collisions:
            player.take_damage(5, screen)
        if player.health <= 0:
            boss_battle_running = False
        if all(b.health <= 0 for b in bosses):
            score += 50 * len(bosses)
            explosion = Explosion(bosses[0].rect.center)
            all_sprites.add(explosion)
            flash_transition(screen, frozen_bg, frozen_bg_y)
            boss_battle_running = False
        screen.blit(frozen_bg, (0, frozen_bg_y))
        all_sprites.draw(screen)
        for boss in bosses:
            boss.draw_health_bar(screen)
        player.draw_health_bar(screen)
        pygame.display.flip()
    if player.health > 0:
        if boss_class == Boss:
            pygame.mixer.music.load(resource_path("assets/fx/bg-music.mp3"))
        else:
            pygame.mixer.music.load(resource_path("assets/fx/bg-music2.mp3"))
        pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
        pygame.mixer.music.play(-1)
    return score

# --------------------------------------------------
# Level Runner Function
# --------------------------------------------------
def run_level(level_number, player):
    global all_sprites, bullets, enemies, enemy2_group, enemy3_group, powerups, boss_bullets, enemy_bullets, level_progress, overall_score, score_multiplier, DOUBLE_SCORE_ACTIVE

    # Initialize score multiplier to 1.0 at the start of each level
    score_multiplier = 1.0
    DOUBLE_SCORE_ACTIVE = False
    double_score_start_time = 0  # Track when double score was activated

    config = copy.deepcopy(LEVELS[level_number])
    if game_mode == "easy":
        for key in config['powerups']:
            config['powerups'][key] = int(config['powerups'][key] / 2)
    freeze_effect_active = False
    freeze_effect_start_time = 0
    freeze_effect_duration = 3000
    freeze_effect_initial_alpha = 150
    bg_image = pygame.image.load(resource_path(config['background_image'])).convert()
    bg_rect = bg_image.get_rect()
    bg_image = pygame.transform.scale(bg_image, (WIDTH, bg_rect.height))
    bg_y = -(bg_rect.height - HEIGHT)
    pygame.mixer.music.load(resource_path(config['background_music']))
    pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
    pygame.mixer.music.play(-1)
    all_sprites = pygame.sprite.Group()
    bullets = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    enemy2_group = pygame.sprite.Group()
    enemy3_group = pygame.sprite.Group()
    powerups = pygame.sprite.Group()
    boss_bullets = pygame.sprite.Group()
    enemy_bullets = pygame.sprite.Group()
    level_progress = 0
    all_sprites.add(player)
    damage_factor = 1 if game_mode == "normal" else 0.5
    for wave_conf in config['waves']:
        wave_number = wave_conf['wave_number']
        check_wave_message(wave_number, level_progress)
        for enemy_pattern in wave_conf['enemy_patterns']:
            if not isinstance(enemy_pattern, dict):
                continue
            for _ in range(enemy_pattern['count']):
                new_enemy = spawn_enemy(enemy_pattern, game_level=level_number, player=player)
                all_sprites.add(new_enemy)
                if isinstance(new_enemy, Enemy3):
                    enemy3_group.add(new_enemy)
                elif isinstance(new_enemy, Enemy2):
                    enemy2_group.add(new_enemy)
                else:
                    enemies.add(new_enemy)
        running_wave = True
        clock = pygame.time.Clock()
        while running_wave and player.health > 0:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if confirm_quit(screen):
                            return (None, None)
                    elif event.key == pygame.K_p:
                        pause_game(screen)
                    elif event.key == pygame.K_SPACE:
                        player.shoot()
                    elif event.key == pygame.K_m and player.homing_missile_ammo > 0:
                        rocket_sound.play()
                        targets = []
                        for group in [enemies, enemy2_group, enemy3_group]:
                            targets.extend(group.sprites())
                        targets.sort(key=lambda enemy: math.hypot(enemy.rect.centerx - player.rect.centerx,
                                                                enemy.rect.centery - player.rect.centery))
                        missiles = []
                        for t in targets[:4]:
                            missile = PlayerHomingMissile(player.rect.centerx, player.rect.top, t, speed=5)
                            missiles.append(missile)
                        if missiles:
                            all_sprites.add(*missiles)
                        player.homing_missile_ammo -= 1
                    elif event.key == pygame.K_0:
                        level_progress = 500
                elif event.type == DOUBLE_SCORE_END_EVENT:
                    score_multiplier = 1.0
                    DOUBLE_SCORE_ACTIVE = False
                    print("Double Score deactivated! Multiplier reset to:", score_multiplier)  # Debug print
                    pygame.time.set_timer(DOUBLE_SCORE_END_EVENT, 0)
            all_sprites.update()
            current_wave = min((level_progress // 100) + 1, 5)
            check_wave_message(current_wave, level_progress)
            hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
            for hit in hits:
                update_combo_and_score(pygame.time.get_ticks(), hit)
                
            for e2 in enemy2_group.copy():
                hit_list = pygame.sprite.spritecollide(e2, bullets, True)
                for hit in hit_list:
                    e2.health -= 5
                    if e2.health <= 0:
                        # Update combo system for Enemy2 kills
                        current_time = pygame.time.get_ticks()
                        update_combo_and_score(current_time, e2)
                        explosion = Explosion(e2.rect.center)
                        all_sprites.add(explosion)
                        enemy2_kill_sound.play()
                        e2.kill()
                        total_enemies = len(enemies) + len(enemy2_group) + len(enemy3_group)
                        if total_enemies < config.get('max_enemies', 12):
                            chosen_pattern = random.choice([p for wave in config['waves'] if wave['wave_number'] == current_wave for p in wave['enemy_patterns']])
                            replacement = spawn_enemy(chosen_pattern, game_level=level_number, player=player)
                            all_sprites.add(replacement)
                            if isinstance(replacement, Enemy3):
                                enemy3_group.add(replacement)
                            elif isinstance(replacement, Enemy2):
                                enemy2_group.add(replacement)
                            else:
                                enemies.add(replacement)

            for e3 in enemy3_group.copy():
                hit_list = pygame.sprite.spritecollide(e3, bullets, True)
                for hit in hit_list:
                    e3.health -= 5
                    if e3.health <= 0:
                        # Update combo system for Enemy3 kills
                        current_time = pygame.time.get_ticks()
                        update_combo_and_score(current_time, e3)
                        explosion = Explosion(e3.rect.center)
                        all_sprites.add(explosion)
                        enemy3_kill_sound.play()
                        e3.kill()
                        total_enemies = len(enemies) + len(enemy2_group) + len(enemy3_group)
                        if total_enemies < config.get('max_enemies', 12):
                            chosen_pattern = random.choice([p for wave in config['waves'] if wave['wave_number'] == current_wave for p in wave['enemy_patterns']])
                            replacement = spawn_enemy(chosen_pattern, game_level=level_number, player=player)
                            all_sprites.add(replacement)
                            if isinstance(replacement, Enemy3):
                                enemy3_group.add(replacement)
                            elif isinstance(replacement, Enemy2):
                                enemy2_group.add(replacement)
                            else:
                                enemies.add(replacement)
            for group in [enemies, enemy2_group, enemy3_group]:
                for hit in pygame.sprite.spritecollide(player, group, True, pygame.sprite.collide_mask):
                    player.take_damage(int(10 * damage_factor), screen)  # Colliding with enemies deals 10 damage
            if pygame.sprite.spritecollide(player, enemy_bullets, True):
                player.take_damage(int(5 * damage_factor), screen)
            total_enemies = len(enemies) + len(enemy2_group) + len(enemy3_group)
            if total_enemies < config.get('max_enemies', 12):
                chosen_pattern = get_wave_pattern_config(config, current_wave)
                extra_enemy = spawn_enemy(chosen_pattern, game_level=level_number, player=player)
                extra_enemy = safe_spawn(extra_enemy, player)  # <-- safe spawn here
                all_sprites.add(extra_enemy)
                if isinstance(extra_enemy, Enemy3):
                    enemy3_group.add(extra_enemy)
                elif isinstance(extra_enemy, Enemy2):
                    enemy2_group.add(extra_enemy)
                else:
                    enemies.add(extra_enemy)
            if level_progress >= config['powerups']['next_bomb_threshold'] and not any(isinstance(p, BombPowerUp) for p in powerups):
                bomb = BombPowerUp((random.randrange(50, WIDTH-50), -30))
                all_sprites.add(bomb)
                powerups.add(bomb)
                config['powerups']['next_bomb_threshold'] += 93
            if level_progress >= config['powerups']['next_slow_threshold'] and not any(isinstance(p, SlowPowerUp) for p in powerups):
                slow = SlowPowerUp((random.randrange(50, WIDTH-50), -30))
                all_sprites.add(slow)
                powerups.add(slow)
                config['powerups']['next_slow_threshold'] += 128
            if level_progress >= config['powerups']['next_health_threshold'] and not any(isinstance(p, HealthPowerUp) for p in powerups):
                heart = HealthPowerUp((random.randrange(50, WIDTH-50), -30))
                all_sprites.add(heart)
                powerups.add(heart)
                config['powerups']['next_health_threshold'] += 123
            if level_progress >= config['powerups']['next_triple_threshold'] and not any(isinstance(p, TripleShotPowerUp) for p in powerups):
                triple = TripleShotPowerUp((random.randrange(50, WIDTH-50), -30))
                all_sprites.add(triple)
                powerups.add(triple)
                config['powerups']['next_triple_threshold'] += 85
            if level_progress >= config['powerups']['next_missile_threshold'] and not any(isinstance(p, MissilePowerUp) for p in powerups):
                missile = MissilePowerUp((random.randrange(50, WIDTH-50), -30))
                all_sprites.add(missile)
                powerups.add(missile)
                config['powerups']['next_missile_threshold'] += 35
            if level_progress >= config['powerups']['next_mega_health_threshold'] and not any(isinstance(p, MegaHealthPowerUp) for p in powerups):
                mega_health = MegaHealthPowerUp((random.randrange(50, WIDTH-50), -30))
                all_sprites.add(mega_health)
                powerups.add(mega_health)
                config['powerups']['next_mega_health_threshold'] += 286
            if level_progress >= config['powerups'].get('next_five_flames_threshold', 200) and not any(isinstance(p, FiveFlamesShotPowerUp) for p in powerups):
                five_flames_powerup = FiveFlamesShotPowerUp((random.randrange(50, WIDTH-50), -30))
                all_sprites.add(five_flames_powerup)
                powerups.add(five_flames_powerup)
                config['powerups']['next_five_flames_threshold'] += 141
            if level_progress >= config['powerups']['next_double_score_threshold'] and not any(isinstance(p, DoubleScorePowerUp) for p in powerups):
                double_score = DoubleScorePowerUp((random.randrange(50, WIDTH-50), -30))
                all_sprites.add(double_score)
                powerups.add(double_score)
                config['powerups']['next_double_score_threshold'] += 150
            powerup_hits = pygame.sprite.spritecollide(player, powerups, True, pygame.sprite.collide_mask)
            if powerup_hits:
                for powerup in powerup_hits:
                    if isinstance(powerup, BombPowerUp):
                        bomb_channel.play(bomb_explosion_sound)
                        for e in list(enemies) + list(enemy2_group) + list(enemy3_group):
                            overall_score += int(1 * score_multiplier)
                            explosion = Explosion(e.rect.center)
                            all_sprites.add(explosion)
                            e.kill()
                            # Create a replacement enemy and ensure it doesn't spawn too close:
                            chosen = get_wave_pattern_config(config, current_wave)
                            new_e = spawn_enemy(chosen, game_level=level_number, player=player)
                            new_e = safe_spawn(new_e, player)  # <-- safe spawn here
                            all_sprites.add(new_e)
                            if isinstance(new_e, Enemy3):
                                enemy3_group.add(new_e)
                            elif isinstance(new_e, Enemy2):
                                enemy2_group.add(new_e)
                            else:
                                enemies.add(new_e)
                        bomb_flash_effect(screen, duration=200, shake_intensity=8)
                    elif isinstance(powerup, SlowPowerUp):
                        slow_powerup_sound.play()
                        activate_slow_effect()
                        freeze_effect_active = True
                        freeze_effect_start_time = pygame.time.get_ticks()
                    elif isinstance(powerup, HealthPowerUp):
                        powerup_sound.play()
                        player.health = min(150, player.health + 50)
                    elif isinstance(powerup, MegaHealthPowerUp):
                        powerup_sound.play()
                        player.health = min(150, player.health + 150)
                    elif isinstance(powerup, TripleShotPowerUp):
                        powerup_sound.play()
                        player.triple_shot_active = True
                        player.triple_shot_ammo = 200 if game_mode == "easy" else 75
                    elif isinstance(powerup, MissilePowerUp):
                        powerup_sound.play()
                        if player.homing_missile_ammo < 3:
                            player.homing_missile_ammo += 1
                    elif isinstance(powerup, FiveFlamesShotPowerUp):
                        powerup_sound.play()
                        player.five_flames_shot_active = True
                        player.five_flames_shot_ammo = 90 if game_mode == "easy" else 55
                    elif isinstance(powerup, DoubleScorePowerUp):
                        powerup_sound.play()
                        score_multiplier = 2.0
                        DOUBLE_SCORE_ACTIVE = True
                        double_score_start_time = pygame.time.get_ticks()  # Record activation time
                        print("Double Score activated! Multiplier set to:", score_multiplier)
                        pygame.time.set_timer(DOUBLE_SCORE_END_EVENT, 10000)
                    else:
                        powerup_sound.play()
            bg_y += SCROLL_SPEED
            if bg_y >= 0:
                bg_y = -(bg_rect.height - HEIGHT)
            screen.blit(bg_image, (0, bg_y))
            all_sprites.draw(screen)
            for e2 in enemy2_group:
                e2.draw_health_bar(screen)
            for e3 in enemy3_group:
                e3.draw_health_bar(screen)
            player.draw_health_bar(screen)
            draw_progress_bar(screen, level_progress)
            draw_wave_message(screen)
            draw_score(screen, overall_score)
            # Draw the double score countdown if active
            if DOUBLE_SCORE_ACTIVE:
                elapsed = (pygame.time.get_ticks() - double_score_start_time) / 1000  # Convert to seconds
                time_left = max(0, 10 - int(elapsed))  # Countdown from 10 seconds
                countdown_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 48)
                label_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 20)  # Smaller font for label
                
                # Render the timer
                countdown_text = countdown_font.render(str(time_left), True, (255, 215, 0))  # Gold color
                countdown_rect = countdown_text.get_rect(bottomright=(WIDTH - 20, HEIGHT - 35))  # Moved up to make room for label
                
                # Render "Double" label
                label_text = label_font.render("Double", True, (255, 215, 0))  # Same gold color
                label_rect = label_text.get_rect(bottomright=(WIDTH - 20, HEIGHT - 10))
                
                # Add a subtle glow effect that covers both elements
                combined_rect = pygame.Rect(
                    min(countdown_rect.left, label_rect.left) - 10,
                    countdown_rect.top - 10,
                    max(countdown_rect.width, label_rect.width) + 20,
                    (label_rect.bottom - countdown_rect.top) + 20
                )
                glow_surf = pygame.Surface((combined_rect.width, combined_rect.height), pygame.SRCALPHA)
                pygame.draw.rect(glow_surf, (255, 215, 0, 30), glow_surf.get_rect(), border_radius=10)
                
                # Draw everything
                screen.blit(glow_surf, combined_rect)
                screen.blit(countdown_text, countdown_rect)
                screen.blit(label_text, label_rect)
            if freeze_effect_active:
                elapsed = pygame.time.get_ticks() - freeze_effect_start_time
                if elapsed < freeze_effect_duration:
                    alpha = int(freeze_effect_initial_alpha * (1 - elapsed / freeze_effect_duration))
                    overlay = pygame.Surface((WIDTH, HEIGHT))
                    overlay.fill((173, 216, 230))
                    overlay.set_alpha(alpha)
                    screen.blit(overlay, (0, 0))
                else:
                    freeze_effect_active = False
            pygame.display.flip()
            if (len(enemies) + len(enemy2_group) + len(enemy3_group)) == 0 or level_progress >= 500:
                running_wave = False
        if level_progress >= 500:
            break
    boss_defeated = False
    if player.health > 0 and level_progress >= 500:
        boss_class_name = config['boss']['class']
        if boss_class_name == 'Boss2':
            boss_class = Boss2
        elif boss_class_name == 'Boss3':
            boss_class = Boss3
        elif boss_class_name == 'Boss4':
            boss_class = Boss4
        else:
            boss_class = Boss
        overall_score = run_boss_battle(overall_score, player, bg_image, bg_y, boss_class, config['boss']['music'])
        # If this is the final level (e.g. level 4), play the end credits
        if boss_class == Boss4:
            show_end_credits(screen)
            # After the credits, if in normal mode and a high score is achieved, go to high score input;
            # if in easy mode, return straight to the home screen.
            if game_mode == "normal" and is_high_score(overall_score):
                handle_high_score(screen, overall_score)
                show_leaderboard(screen)
            # Else, simply break back to home screen.
            boss_defeated = True
        else:
            if player.health > 0:
                boss_defeated = True
    return overall_score, boss_defeated

def update_combo_and_score(current_time, enemy):
    if current_time - game.last_hit_time < game.combo_timeout:
        game.combo += 1
        game.combo_multiplier = min(5, 1 + (game.combo // 10))  # Increase multiplier every 10 hits, max x4
    else:
        game.combo = 1
        game.combo_multiplier = 1
    game.last_hit_time = current_time
    
    # Apply combo multiplier to score
    combo_score = int(1 * score_multiplier * game.combo_multiplier)
    global overall_score, level_progress
    overall_score += combo_score
    level_progress += 1
    enemy_hit_sound.play()
    explosion = Explosion(enemy.rect.center)
    all_sprites.add(explosion)

# --------------------------------------------------
# Main Game Loop encapsulated in a Game Class
# --------------------------------------------------
class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.reset_globals()
        self.load_sounds()
        # Hide the mouse cursor during gameplay
        pygame.mouse.set_visible(False)
        # Add combo system variables
        self.combo = 0
        self.combo_multiplier = 1
        self.last_hit_time = 0
        self.combo_timeout = 2000  # 2 seconds to maintain combo

    def reset_globals(self):
        global overall_score, level_progress, all_sprites, bullets, enemies, enemy2_group, enemy3_group, powerups, boss_bullets, enemy_bullets
        overall_score = 0
        level_progress = 0
        all_sprites = pygame.sprite.Group()
        bullets = pygame.sprite.Group()
        enemies = pygame.sprite.Group()
        enemy2_group = pygame.sprite.Group()
        enemy3_group = pygame.sprite.Group()
        powerups = pygame.sprite.Group()
        boss_bullets = pygame.sprite.Group()
        enemy_bullets = pygame.sprite.Group()
        self.combo = 0
        self.combo_multiplier = 1
        self.last_hit_time = 0

    def load_sounds(self):
        global bomb_channel, bomb_explosion_sound, bullet_sound, player_damage_sound, enemy_hit_sound, player_explosion_sound, powerup_sound, boss2_laser_sound, five_flames_shot_sound, triple_shot_sound, rocket_sound, boss_kill_sound, enemy3_kill_sound, enemy2_kill_sound, slow_powerup_sound
        bomb_channel = pygame.mixer.Channel(0)
        bomb_explosion_sound = pygame.mixer.Sound(resource_path("assets/fx/bomb-explosion.mp3"))
        bomb_explosion_sound.set_volume(0.5)
        bullet_sound = pygame.mixer.Sound(resource_path("assets/fx/player-bullet.mp3"))
        bullet_sound.set_volume(BULLET_SOUND_VOLUME)
        player_damage_sound = pygame.mixer.Sound(resource_path("assets/fx/player-damage.mp3"))
        player_damage_sound.set_volume(PLAYER_DAMAGE_VOLUME)
        enemy_hit_sound = pygame.mixer.Sound(resource_path("assets/fx/enemy-hit.mp3"))
        enemy_hit_sound.set_volume(ENEMY_HIT_VOLUME)
        player_explosion_sound = pygame.mixer.Sound(resource_path("assets/fx/player-explosion.mp3"))
        player_explosion_sound.set_volume(PLAYER_EXPLOSION_VOLUME)
        powerup_sound = pygame.mixer.Sound(resource_path("assets/fx/power-up.mp3"))
        boss2_laser_sound = pygame.mixer.Sound(resource_path("assets/fx/boss2lazer.mp3"))
        boss2_laser_sound.set_volume(0.3)
        five_flames_shot_sound = pygame.mixer.Sound(resource_path("assets/fx/five-flames-sound.mp3"))
        five_flames_shot_sound.set_volume(0.6)
        triple_shot_sound = pygame.mixer.Sound(resource_path("assets/fx/triple-shot-sound.mp3"))
        triple_shot_sound.set_volume(0.4)
        rocket_sound = pygame.mixer.Sound(resource_path("assets/fx/rocket-sound.mp3"))
        rocket_sound.set_volume(0.9)
        boss_kill_sound = pygame.mixer.Sound(resource_path("assets/fx/boss-kill-sound.mp3"))
        boss_kill_sound.set_volume(0.3)
        enemy3_kill_sound = pygame.mixer.Sound(resource_path("assets/fx/enemy3-kill-sound.mp3"))
        enemy3_kill_sound.set_volume(0.3)
        enemy2_kill_sound = pygame.mixer.Sound(resource_path("assets/fx/enemy2-kill-sound.mp3"))
        enemy2_kill_sound.set_volume(0.3)
        slow_powerup_sound = pygame.mixer.Sound(resource_path("assets/fx/slow-powerup-sound.mp3"))
        slow_powerup_sound.set_volume(0.3)

    def show_home_page(self):
        clip = VideoFileClip(resource_path("assets/homepage-bg.mp4")).resized((WIDTH, HEIGHT))
        pygame.mixer.music.load(resource_path("assets/fx/home-music.mp3"))
        pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
        pygame.mixer.music.play(-1)
        start_time = pygame.time.get_ticks()
        hs_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 18)
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        powerup_sound.play()
                        pygame.time.delay(200)
                        return
                    elif event.key == pygame.K_s:
                        self.show_leaderboard()
                        pygame.event.clear()
                        waiting = True
                        while waiting:
                            for ev in pygame.event.get():
                                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_SPACE, pygame.K_RETURN):
                                    waiting = False
                            self.clock.tick(FPS)
            current_time = (pygame.time.get_ticks() - start_time) / 1000.0
            frame = clip.get_frame(current_time % clip.duration)
            frame_surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
            self.screen.blit(frame_surface, (0, 0))
            hs_text = hs_font.render("Press S for High Scores", True, WHITE)
            self.screen.blit(hs_text, hs_text.get_rect(center=(WIDTH // 2, HEIGHT - 20)))
            pygame.display.flip()
            self.clock.tick(FPS)

    def show_leaderboard(self):
        bg = pygame.image.load(resource_path("assets/high-score-bg.png")).convert()
        bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
        self.screen.blit(bg, (0, 0))
        title_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 50)
        entry_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 30)
        title_surface = render_text_with_outline("High Scores", title_font, WHITE, BLACK, outline_width=2)
        self.screen.blit(title_surface, title_surface.get_rect(center=(WIDTH // 2, 80)))
        scores = load_high_scores()
        for i, entry in enumerate(scores):
            entry_text = f"{i+1}. {entry['name']} - {entry['score']}"
            entry_surface = render_text_with_outline(entry_text, entry_font, WHITE, BLACK, outline_width=2)
            self.screen.blit(entry_surface, entry_surface.get_rect(center=(WIDTH // 2, 150 + i * 40)))
        pygame.display.flip()
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    waiting = False
                elif event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

    def main_loop(self):
        global game_mode
        while True:
            self.reset_globals()
            self.show_home_page()
            game_mode = select_game_mode(self.screen)
            print("Selected mode:", game_mode)
            player = Player()
            current_level = 1
            while player.health > 0:
                result = run_level(current_level, player)
                if result == (None, None):
                    break
                score, boss_defeated = result
                if not boss_defeated:
                    break
                if current_level == 2:
                    cont = show_continue_screen2(self.screen)
                elif current_level == 3:
                    print("Level 3 continue screen placeholder: using default continue screen.")
                    cont = show_continue_screen(self.screen)
                else:
                    cont = show_continue_screen(self.screen)
                if not cont:
                    break
                current_level += 1
                if current_level > max(LEVELS.keys()):
                    current_level = 1
            if result == (None, None):
                continue
            decision = show_game_over_screen(overall_score)
            if game_mode == "normal" and is_high_score(overall_score):
                handle_high_score(self.screen, overall_score)
                self.show_leaderboard()
            if decision:
                continue
            else:
                pygame.quit()
                sys.exit()

def select_game_mode(screen):
    selected_mode = "normal"
    normal_bg = pygame.image.load(resource_path("assets/normal-mode-bg.png")).convert()
    normal_bg = pygame.transform.scale(normal_bg, (WIDTH, HEIGHT))
    easy_bg = pygame.image.load(resource_path("assets/easy-mode-bg.png")).convert()
    easy_bg = pygame.transform.scale(easy_bg, (WIDTH, HEIGHT))
    pygame.mixer.music.load(resource_path("assets/fx/mode-select.mp3"))
    pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
    pygame.mixer.music.play(-1)
    clock = pygame.time.Clock()
    font = pygame.font.Font(resource_path("assets/Orbitron-SemiBold.ttf"), 20)
    prompt_text = "Use Up/Down arrows.\nPress Space to confirm."
    active = True
    while active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    selected_mode = "easy" if selected_mode == "normal" else "normal"
                elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    active = False
        if selected_mode == "normal":
            screen.blit(normal_bg, (0, 0))
        else:
            screen.blit(easy_bg, (0, 0))
        prompt_lines = prompt_text.split("\n")
        line_spacing = 5
        start_y = HEIGHT - 50 - (len(prompt_lines) * (font.get_height() + line_spacing)) // 2
        for line in prompt_lines:
            line_surface = font.render(line, True, WHITE)
            line_rect = line_surface.get_rect(center=(WIDTH // 2, start_y))
            screen.blit(line_surface, line_rect)
            start_y += font.get_height() + line_spacing
        mode_surface = font.render("Mode: " + selected_mode.capitalize(), True, WHITE)
        mode_rect = mode_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(mode_surface, mode_rect)
        pygame.display.flip()
        clock.tick(FPS)
    pygame.mixer.music.stop()
    return selected_mode

def show_end_credits(screen):
    """
    Plays the end credits video (assets/end-credits.mp4) on loop with
    high-score-music.mp3. The video and music loop until the player presses SPACE.
    """
    clip = VideoFileClip(resource_path("assets/end-credits.mp4")).resized((WIDTH, HEIGHT))
    pygame.mixer.music.load(resource_path("assets/fx/high-score-music.mp3"))
    pygame.mixer.music.set_volume(BG_MUSIC_VOLUME)
    pygame.mixer.music.play(-1)  # loop music
    clock = pygame.time.Clock()
    start_time = pygame.time.get_ticks()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    pygame.mixer.music.stop()
                    return  # Exit the end credits loop
        # Calculate the current frame based on time
        current_time = (pygame.time.get_ticks() - start_time) / 1000.0
        frame = clip.get_frame(current_time % clip.duration)
        frame_surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        screen.blit(frame_surface, (0, 0))
        pygame.display.flip()
        clock.tick(FPS)

# Add score display function
def draw_score(surface, score, x=10, y=10):
    font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 36)
    score_text = f"{score:,}"
    
    # Create outline effect for score
    outline_positions = [(-2, -2), (-2, 2), (2, -2), (2, 2),
                        (-2, 0), (2, 0), (0, -2), (0, 2)]
    
    # Draw dark blue glow for score
    glow_surf = font.render(score_text, True, (0, 150, 255))
    glow_rect = glow_surf.get_rect(topleft=(x, y))
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if dx*dx + dy*dy <= 8:
                surface.blit(glow_surf, (glow_rect.x + dx, glow_rect.y + dy))
    
    # Draw black outline for score
    for dx, dy in outline_positions:
        outline_surf = font.render(score_text, True, (0, 0, 0))
        surface.blit(outline_surf, (x + dx, y + dy))
    
    # Draw main score text
    text_surface = font.render(score_text, True, (188, 233, 235))
    surface.blit(text_surface, (x, y))
    
    # Draw "SCORE" label
    label_font = pygame.font.Font(resource_path("assets/Orbitron-SemiBold.ttf"), 18)
    label_text = "SCORE"
    label_surf = label_font.render(label_text, True, (188, 233, 235))
    surface.blit(label_surf, (x, y + 45))
    
    # Draw combo multiplier with enhanced visibility but less intrusive
    if hasattr(game, 'combo') and game.combo > 0:
        combo_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 24)  # Font for multiplier
        label_font = pygame.font.Font(resource_path("assets/Orbitron-ExtraBold.ttf"), 20)  # Slightly smaller font for "COMBO"
        
        # Create text surfaces
        combo_label = "COMBO"
        combo_value = f"X{game.combo_multiplier}"
        
        # Calculate sizes and positions
        combo_rect = pygame.Rect(WIDTH - 100, 10, 90, 70)  # Made taller to accommodate two lines
        
        # Draw a semi-transparent background with lower opacity
        glow_surf = pygame.Surface((combo_rect.width, combo_rect.height), pygame.SRCALPHA)
        glow_color = (40, 40, 40, 100)  # Dark, more transparent background
        pygame.draw.rect(glow_surf, glow_color, glow_surf.get_rect(), border_radius=5)
        surface.blit(glow_surf, combo_rect)
        
        # Draw "COMBO" text centered on top line
        combo_color = (255, 215, 0) if game.combo_multiplier > 1 else (200, 200, 200)
        label_surf = label_font.render(combo_label, True, combo_color)
        label_rect = label_surf.get_rect(centerx=combo_rect.centerx, top=combo_rect.top + 5)
        
        # Draw multiplier value centered on bottom line
        value_surf = combo_font.render(combo_value, True, combo_color)
        value_rect = value_surf.get_rect(centerx=combo_rect.centerx, top=label_rect.bottom + 5)
        
        # Draw outlines for both texts
        outline_positions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for dx, dy in outline_positions:
            # Outline for COMBO
            outline_label = label_font.render(combo_label, True, (0, 0, 0))
            surface.blit(outline_label, (label_rect.x + dx, label_rect.y + dy))
            
            # Outline for multiplier
            outline_value = combo_font.render(combo_value, True, (0, 0, 0))
            surface.blit(outline_value, (value_rect.x + dx, value_rect.y + dy))
        
        # Draw the final text surfaces
        surface.blit(label_surf, label_rect)
        surface.blit(value_surf, value_rect)

# --------------------------------------------------
# Main Entry Point
# --------------------------------------------------
if __name__ == '__main__':
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Space Blaster")
    pygame.mixer.set_reserved(1)
    game = Game(screen)
    game.main_loop()