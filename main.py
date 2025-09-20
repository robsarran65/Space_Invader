import math
import random
import pygame
from pygame import mixer
import os
import glob

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PLAYER_SPEED = 5
BULLET_SPEED = 10
INVADER_SPEED = 0.4
INVADER_DROP_SPEED = 40
COLLISION_DISTANCE = 27
NUM_OF_ENEMIES = 6
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Game states
MENU = 0
PLAYING = 1
GAME_OVER = 2


class SpaceInvaders:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Space Invaders')
        self.clock = pygame.time.Clock()

        # Game state
        self.game_state = PLAYING
        self.score_value = 0
        self.running = True

        # Load assets
        self.load_assets()

        # Initialize game objects
        self.init_player()
        self.init_invaders()
        self.init_bullets()

    def load_assets(self):
        """Load all game assets with error handling"""
        try:
            # Images
            self.background = pygame.image.load('images/background.jpg')
            self.player_img = pygame.image.load('images/arcade-player.png')
            self.bullet_img = pygame.image.load('images/bullet.png')
            icon = pygame.image.load('images/spaceship.png')
            pygame.display.set_icon(icon)

            # Load all invader images from the images folder
            self.invader_images = self.load_invader_images()

            # Sounds
            mixer.music.load("sound/background.wav")
            mixer.music.play(-1)
            self.bullet_sound = mixer.Sound("sound/laser.wav")
            self.explosion_sound = mixer.Sound("sound/explosion.wav")

        except pygame.error as e:
            print(f"Could not load assets: {e}")
            # Create placeholder surfaces if files don't exist
            self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.background.fill(BLACK)
            self.player_img = pygame.Surface((32, 32))
            self.player_img.fill(WHITE)
            self.bullet_img = pygame.Surface((8, 16))
            self.bullet_img.fill(WHITE)

            # Create placeholder invader images with different colors
            self.invader_images = []
            colors = [(255, 0, 255), (0, 255, 255), (255, 255, 0), (255, 128, 0), (128, 255, 0)]
            for color in colors:
                img = pygame.Surface((32, 32))
                img.fill(color)
                self.invader_images.append(img)

            # Silent sounds if audio files don't exist
            self.bullet_sound = None
            self.explosion_sound = None

        # Fonts (initialize after pygame.init())
        try:
            self.font = pygame.font.Font('freesansbold.ttf', 32)
            self.game_over_font = pygame.font.Font('freesansbold.ttf', 64)
        except pygame.error:
            # Use default font if freesansbold.ttf is not found
            self.font = pygame.font.Font(None, 32)
            self.game_over_font = pygame.font.Font(None, 64)

    def load_invader_images(self):
        """Load all invader images from the images folder"""
        invader_images = []

        # Common image extensions
        extensions = ['*.png', '*.jpg', '*.jpeg', '*.gif', '*.bmp']

        # Files to exclude (non-invader images)
        exclude_files = {
            'background.jpg', 'background.png',
            'arcade-player.png', 'player.png',
            'bullet.png', 'spaceship.png'
        }

        try:
            for extension in extensions:
                # Find all image files in the images folder
                pattern = os.path.join('images', extension)
                for filepath in glob.glob(pattern):
                    filename = os.path.basename(filepath)

                    # Skip non-invader files
                    if filename.lower() not in exclude_files:
                        try:
                            img = pygame.image.load(filepath)
                            invader_images.append(img)
                            print(f"Loaded invader image: {filename}")
                        except pygame.error as e:
                            print(f"Could not load {filename}: {e}")

            if not invader_images:
                print("No invader images found, using default pink invader")
                # Fallback to original pink invader if no images found
                invader_images.append(pygame.image.load('images/pink.png'))

        except Exception as e:
            print(f"Error loading invader images: {e}")
            # Create a default invader image
            default_img = pygame.Surface((32, 32))
            default_img.fill((255, 0, 255))  # Pink
            invader_images.append(default_img)

        return invader_images

        # Fonts
        self.font = pygame.font.Font('freesansbold.ttf', 32)
        self.game_over_font = pygame.font.Font('freesansbold.ttf', 64)

    def init_player(self):
        """Initialize player"""
        self.player_x = SCREEN_WIDTH // 2 - 16  # Center player
        self.player_y = SCREEN_HEIGHT - 100
        self.player_x_change = 0

    def init_invaders(self):
        """Initialize invaders"""
        self.invaders = []
        for i in range(NUM_OF_ENEMIES):
            invader = {
                'x': random.randint(0, SCREEN_WIDTH - 32),
                'y': random.randint(50, 150),
                'x_change': INVADER_SPEED * random.choice([-1, 1]),  # Random direction
                'y_change': INVADER_DROP_SPEED,
                'active': True,
                'image_index': random.randint(0, len(self.invader_images) - 1)  # Random image
            }
            self.invaders.append(invader)

    def init_bullets(self):
        """Initialize bullet system"""
        self.bullets = []

    def handle_events(self):
        """Handle all game events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if self.game_state == PLAYING:
                    if event.key == pygame.K_LEFT:
                        self.player_x_change = -PLAYER_SPEED
                    elif event.key == pygame.K_RIGHT:
                        self.player_x_change = PLAYER_SPEED
                    elif event.key == pygame.K_SPACE:
                        self.fire_bullet()
                elif self.game_state == GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset_game()

            elif event.type == pygame.KEYUP:
                if event.key in [pygame.K_LEFT, pygame.K_RIGHT]:
                    self.player_x_change = 0

    def fire_bullet(self):
        """Fire a bullet from player position"""
        bullet = {
            'x': self.player_x + 16,  # Center of player
            'y': self.player_y,
            'active': True
        }
        self.bullets.append(bullet)

        if self.bullet_sound:
            self.bullet_sound.play()

    def update_player(self):
        """Update player position"""
        if self.game_state != PLAYING:
            return

        self.player_x += self.player_x_change

        # Keep player within screen bounds
        if self.player_x < 0:
            self.player_x = 0
        elif self.player_x > SCREEN_WIDTH - 32:
            self.player_x = SCREEN_WIDTH - 32

    def update_invaders(self):
        """Update invader positions and behavior"""
        if self.game_state != PLAYING:
            return

        for invader in self.invaders:
            if not invader['active']:
                continue

            # Move invader horizontally
            invader['x'] += invader['x_change']

            # Check for screen edge collision
            if invader['x'] <= 0 or invader['x'] >= SCREEN_WIDTH - 32:
                invader['x_change'] *= -1  # Reverse direction
                invader['y'] += invader['y_change']  # Move down

            # Check if invader reached bottom (game over)
            if invader['y'] > SCREEN_HEIGHT - 150:
                self.game_state = GAME_OVER
                return

    def update_bullets(self):
        """Update bullet positions"""
        if self.game_state != PLAYING:
            return

        for bullet in self.bullets[:]:  # Use slice to safely modify list
            if bullet['active']:
                bullet['y'] -= BULLET_SPEED

                # Remove bullet if it goes off screen
                if bullet['y'] < 0:
                    bullet['active'] = False
                    self.bullets.remove(bullet)

    def check_collisions(self):
        """Check for bullet-invader collisions"""
        if self.game_state != PLAYING:
            return

        for bullet in self.bullets[:]:
            if not bullet['active']:
                continue

            for invader in self.invaders:
                if not invader['active']:
                    continue

                if self.is_collision(invader['x'], invader['y'], bullet['x'], bullet['y']):
                    # Handle collision
                    if self.explosion_sound:
                        self.explosion_sound.play()

                    bullet['active'] = False
                    invader['active'] = False
                    self.bullets.remove(bullet)
                    self.score_value += 10

                    # Respawn invader after a delay or create new wave
                    self.respawn_invader(invader)
                    break

    def is_collision(self, invader_x, invader_y, bullet_x, bullet_y):
        """Check if bullet collides with invader"""
        distance = math.sqrt(
            math.pow(invader_x - bullet_x, 2) +
            math.pow(invader_y - bullet_y, 2)
        )
        return distance < COLLISION_DISTANCE

    def respawn_invader(self, invader):
        """Respawn invader at random position"""
        invader['x'] = random.randint(0, SCREEN_WIDTH - 32)
        invader['y'] = random.randint(50, 150)
        invader['x_change'] = INVADER_SPEED * random.choice([-1, 1])
        invader['active'] = True
        invader['image_index'] = random.randint(0, len(self.invader_images) - 1)  # New random image

    def draw_player(self):
        """Draw the player"""
        self.screen.blit(self.player_img, (self.player_x, self.player_y))

    def draw_invaders(self):
        """Draw all active invaders"""
        for invader in self.invaders:
            if invader['active']:
                invader_img = self.invader_images[invader['image_index']]
                self.screen.blit(invader_img, (invader['x'], invader['y']))

    def draw_bullets(self):
        """Draw all active bullets"""
        for bullet in self.bullets:
            if bullet['active']:
                self.screen.blit(self.bullet_img, (bullet['x'], bullet['y']))

    def draw_score(self):
        """Draw the score"""
        score_text = self.font.render(f"Score: {self.score_value}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

    def draw_game_over(self):
        """Draw game over screen"""
        game_over_text = self.game_over_font.render("GAME OVER", True, WHITE)
        restart_text = self.font.render("Press R to Restart", True, WHITE)

        # Center the text
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))

        self.screen.blit(game_over_text, game_over_rect)
        self.screen.blit(restart_text, restart_rect)

    def reset_game(self):
        """Reset the game to initial state"""
        self.game_state = PLAYING
        self.score_value = 0
        self.bullets.clear()
        self.init_player()
        self.init_invaders()

    def update(self):
        """Update all game objects"""
        self.update_player()
        self.update_invaders()
        self.update_bullets()
        self.check_collisions()

    def draw(self):
        """Draw everything to the screen"""
        # Clear screen with background
        self.screen.blit(self.background, (0, 0))

        if self.game_state == PLAYING:
            self.draw_player()
            self.draw_invaders()
            self.draw_bullets()
            self.draw_score()
        elif self.game_state == GAME_OVER:
            self.draw_player()  # Show final positions
            self.draw_invaders()
            self.draw_bullets()
            self.draw_score()
            self.draw_game_over()

        pygame.display.flip()

    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()


# Run the game
if __name__ == "__main__":
    game = SpaceInvaders()
    game.run()
