#!/usr/bin/env python3

import pygame
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
SKY_BLUE = (92, 148, 252)
GROUND_BROWN = (222, 116, 60)
BRICK_RED = (168, 74, 50)
QUESTION_YELLOW = (255, 200, 0)
PIPE_GREEN = (0, 168, 0)
MARIO_RED = (255, 0, 0)
MARIO_BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
CLOUD_WHITE = (248, 248, 248)

# Game settings
GRAVITY = 0.8
JUMP_STRENGTH = -15
MOVE_SPEED = 5

# Stage length (like World 1-1)
STAGE_LENGTH = 6400

class Platform:
    def __init__(self, x, y, width, height, color, platform_type="ground"):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.type = platform_type

    def draw(self, screen, camera_x):
        pygame.draw.rect(screen, self.color, (self.rect.x - camera_x, self.rect.y, self.rect.width, self.rect.height))
        if self.type == "brick":
            # Draw brick pattern
            for i in range(0, self.rect.width, 32):
                for j in range(0, self.rect.height, 32):
                    pygame.draw.rect(screen, BLACK, (self.rect.x - camera_x + i, self.rect.y + j, 32, 32), 2)
        elif self.type == "question":
            # Draw question mark
            pygame.draw.rect(screen, BLACK, (self.rect.x - camera_x, self.rect.y, self.rect.width, self.rect.height), 3)
            font = pygame.font.Font(None, 40)
            text = font.render("?", True, BLACK)
            text_rect = text.get_rect(center=(self.rect.x - camera_x + self.rect.width // 2, self.rect.y + self.rect.height // 2))
            screen.blit(text, text_rect)
        elif self.type == "pipe":
            # Draw pipe details
            pygame.draw.rect(screen, BLACK, (self.rect.x - camera_x, self.rect.y, self.rect.width, self.rect.height), 3)
            pygame.draw.rect(screen, (0, 200, 0), (self.rect.x - camera_x, self.rect.y, self.rect.width, 20))

class Mario:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 32, 44)
        self.vel_y = 0
        self.vel_x = 0
        self.on_ground = False

    def update(self, platforms):
        # Apply gravity
        self.vel_y += GRAVITY

        # Move vertically
        self.rect.y += self.vel_y

        # Check for collisions
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:  # Falling down
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:  # Jumping up
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0

        # Move horizontally
        self.rect.x += self.vel_x

        # Check horizontal collisions
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_x > 0:  # Moving right
                    self.rect.right = platform.rect.left
                elif self.vel_x < 0:  # Moving left
                    self.rect.left = platform.rect.right

        # Keep Mario on screen vertically
        if self.rect.top < 0:
            self.rect.top = 0
            self.vel_y = 0

        # Fall off the world
        if self.rect.top > SCREEN_HEIGHT:
            return True  # Game over

        return False

    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_STRENGTH

    def draw(self, screen, camera_x):
        # Draw Mario (simple representation)
        # Red cap
        pygame.draw.rect(screen, MARIO_RED, (self.rect.x - camera_x, self.rect.y, 32, 16))
        # Face
        pygame.draw.rect(screen, (255, 206, 180), (self.rect.x - camera_x, self.rect.y + 16, 32, 12))
        # Overalls
        pygame.draw.rect(screen, MARIO_BLUE, (self.rect.x - camera_x, self.rect.y + 28, 32, 16))
        # Outline
        pygame.draw.rect(screen, BLACK, (self.rect.x - camera_x, self.rect.y, 32, 44), 2)

class Cloud:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def draw(self, screen, camera_x):
        # Draw simple cloud
        pygame.draw.ellipse(screen, CLOUD_WHITE, (self.x - camera_x, self.y, 60, 30))
        pygame.draw.ellipse(screen, CLOUD_WHITE, (self.x - camera_x + 20, self.y - 10, 60, 30))
        pygame.draw.ellipse(screen, CLOUD_WHITE, (self.x - camera_x + 40, self.y, 60, 30))

def create_stage():
    platforms = []

    # Main ground
    platforms.append(Platform(0, 520, STAGE_LENGTH, 80, GROUND_BROWN, "ground"))

    # First section - stepping blocks
    platforms.append(Platform(512, 420, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(640, 360, 64, 32, QUESTION_YELLOW, "question"))
    platforms.append(Platform(768, 420, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(832, 420, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(896, 420, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(768, 300, 64, 32, QUESTION_YELLOW, "question"))

    # First pipe
    platforms.append(Platform(1024, 420, 64, 100, PIPE_GREEN, "pipe"))

    # Floating bricks
    platforms.append(Platform(1280, 360, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(1344, 360, 64, 32, QUESTION_YELLOW, "question"))
    platforms.append(Platform(1408, 360, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(1472, 360, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(1536, 360, 64, 32, QUESTION_YELLOW, "question"))

    # Second pipe (taller)
    platforms.append(Platform(1792, 388, 64, 132, PIPE_GREEN, "pipe"))

    # Stairs
    platforms.append(Platform(2048, 488, 32, 32, BRICK_RED, "brick"))
    platforms.append(Platform(2080, 456, 32, 64, BRICK_RED, "brick"))
    platforms.append(Platform(2112, 424, 32, 96, BRICK_RED, "brick"))
    platforms.append(Platform(2144, 392, 32, 128, BRICK_RED, "brick"))

    # Gap with floating platforms
    platforms.append(Platform(2432, 360, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(2560, 360, 64, 32, BRICK_RED, "brick"))

    # Third pipe (tallest)
    platforms.append(Platform(2816, 356, 64, 164, PIPE_GREEN, "pipe"))

    # More question blocks
    platforms.append(Platform(3072, 360, 64, 32, QUESTION_YELLOW, "question"))
    platforms.append(Platform(3200, 360, 64, 32, QUESTION_YELLOW, "question"))
    platforms.append(Platform(3328, 360, 64, 32, QUESTION_YELLOW, "question"))

    # Brick platform
    for i in range(8):
        platforms.append(Platform(3584 + i * 64, 300, 64, 32, BRICK_RED, "brick"))

    # Fourth pipe
    platforms.append(Platform(4096, 420, 64, 100, PIPE_GREEN, "pipe"))

    # More floating platforms
    platforms.append(Platform(4352, 360, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(4480, 320, 64, 32, BRICK_RED, "brick"))
    platforms.append(Platform(4608, 360, 64, 32, BRICK_RED, "brick"))

    # Final staircase to flag
    for i in range(9):
        height = (i + 1) * 32
        platforms.append(Platform(5632 + i * 32, 520 - height, 32, height, BRICK_RED, "brick"))

    # Flag pole platform
    platforms.append(Platform(6080, 200, 16, 320, (128, 128, 128), "pole"))

    # Final ground extension
    platforms.append(Platform(6144, 520, 256, 80, GROUND_BROWN, "ground"))

    return platforms

def create_clouds():
    clouds = []
    clouds.append(Cloud(200, 100))
    clouds.append(Cloud(800, 80))
    clouds.append(Cloud(1400, 120))
    clouds.append(Cloud(2000, 90))
    clouds.append(Cloud(2800, 110))
    clouds.append(Cloud(3600, 85))
    clouds.append(Cloud(4400, 100))
    clouds.append(Cloud(5200, 95))
    clouds.append(Cloud(5800, 105))
    return clouds

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Super Mario - World 1-1 Style")
    clock = pygame.time.Clock()

    # Create game objects
    mario = Mario(100, 400)
    platforms = create_stage()
    clouds = create_clouds()

    # Camera
    camera_x = 0

    # Game state
    game_over = False
    won = False

    # Main game loop
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    mario.jump()
                elif event.key == pygame.K_r and (game_over or won):
                    # Restart
                    mario = Mario(100, 400)
                    camera_x = 0
                    game_over = False
                    won = False

        if not game_over and not won:
            # Handle input
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                mario.vel_x = -MOVE_SPEED
            elif keys[pygame.K_RIGHT]:
                mario.vel_x = MOVE_SPEED
            else:
                mario.vel_x = 0

            # Update Mario
            game_over = mario.update(platforms)

            # Update camera to follow Mario
            camera_x = mario.rect.x - 200
            if camera_x < 0:
                camera_x = 0
            elif camera_x > STAGE_LENGTH - SCREEN_WIDTH:
                camera_x = STAGE_LENGTH - SCREEN_WIDTH

            # Check if won (reached the flag)
            if mario.rect.x > 6080:
                won = True

        # Draw everything
        screen.fill(SKY_BLUE)

        # Draw clouds
        for cloud in clouds:
            cloud.draw(screen, camera_x)

        # Draw platforms
        for platform in platforms:
            # Only draw if visible on screen
            if platform.rect.x - camera_x < SCREEN_WIDTH and platform.rect.x - camera_x + platform.rect.width > 0:
                platform.draw(screen, camera_x)

        # Draw Mario
        mario.draw(screen, camera_x)

        # Draw UI
        font = pygame.font.Font(None, 36)

        if game_over:
            text = font.render("GAME OVER - Press R to Restart", True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            pygame.draw.rect(screen, BLACK, text_rect.inflate(20, 20))
            screen.blit(text, text_rect)
        elif won:
            text = font.render("YOU WIN! - Press R to Restart", True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            pygame.draw.rect(screen, BLACK, text_rect.inflate(20, 20))
            screen.blit(text, text_rect)

        # Draw position indicator
        pos_text = font.render(f"Position: {int(mario.rect.x)}/{STAGE_LENGTH}", True, BLACK)
        screen.blit(pos_text, (10, 10))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
