import pygame
import random
import sys

# --- Constants ---
WIDTH = 480
HEIGHT = 600
FPS = 60

# Define colours (using RGB tuples)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED   = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE  = (0, 0, 255)

# --- Sprite Classes ---

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Create an image (surface) for the player; note attribute name is image
        self.image = pygame.Surface((50, 40))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        # Start near the bottom centre of the screen
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - 10
        self.speed = 5

    def update(self):
        # Move left/right with arrow keys
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
        # Keep the player within the screen bounds
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH

    def shoot(self):
        # Create a new bullet at the top center of the player
        bullet = Bullet(self.rect.centerx, self.rect.top)
        all_sprites.add(bullet)
        bullets.add(bullet)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # Create an image for the bullet
        self.image = pygame.Surface((5, 10))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speedy = -10

    def update(self):
        # Move bullet upward
        self.rect.y += self.speedy
        # Kill bullet if it leaves the screen
        if self.rect.bottom < 0:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Create an image for the enemy
        self.image = pygame.Surface((30, 30))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        # Random x position within screen width minus enemy width
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        # Start at a random y-position above the screen
        self.rect.y = random.randrange(-100, -40)
        self.speedy = random.randrange(2, 6)
        self.speedx = random.randrange(-3, 3)

    def update(self):
        # Move enemy vertically and horizontally
        self.rect.y += self.speedy
        self.rect.x += self.speedx
        # If the enemy goes off-screen, respawn at a new random position above the screen
        if self.rect.top > HEIGHT or self.rect.left < -25 or self.rect.right > WIDTH + 20:
            self.rect.x = random.randrange(WIDTH - self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            self.speedy = random.randrange(2, 6)
            self.speedx = random.randrange(-3, 3)


# --- Pygame Initialization ---

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Top Down Space Shoot 'Em Up")
clock = pygame.time.Clock()

# Create sprite groups
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()

# Instantiate player and add to all_sprites group
player = Player()
all_sprites.add(player)

# Create several enemies and add them to groups
for i in range(8):
    enemy = Enemy()
    all_sprites.add(enemy)
    enemies.add(enemy)

# Score tracking variable
score = 0

# --- Main Game Loop ---
running = True
while running:
    clock.tick(FPS)  # Maintain frame rate

    # Process events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # On key press, if SPACE is pressed, have the player shoot
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                player.shoot()

    # Update all sprites
    all_sprites.update()

    # Check for bullet-enemy collisions; remove both and spawn a new enemy
    hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
    for hit in hits:
        score += 1
        enemy = Enemy()
        all_sprites.add(enemy)
        enemies.add(enemy)

    # Check for enemy-player collision; if collision occurs, end the game
    if pygame.sprite.spritecollideany(player, enemies):
        running = False

    # Draw/render the scene
    screen.fill(BLACK)
    all_sprites.draw(screen)
    
    # Draw the score text in the top-left corner
    font = pygame.font.SysFont("Arial", 20)
    score_text = font.render("Score: " + str(score), True, WHITE)
    screen.blit(score_text, (10, 10))
    
    pygame.display.flip()

pygame.quit()
sys.exit()