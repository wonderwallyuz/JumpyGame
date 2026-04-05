# jumpy_game.py
import pygame
import random
import os
from pygame import mixer


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, 'images')
SOUNDS_DIR = os.path.join(BASE_DIR, 'sounds')
SCORE_FILE = os.path.join(BASE_DIR, 'score.txt')


# initialize pygame
mixer.init()
pygame.init()

# game window
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600

# create game window
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Jumpy Game')

# set frame rate
clock = pygame.time.Clock()
FPS = 60

# load music and sounds (optional - remove if you don't have these)
try:
    pygame.mixer.music.load(os.path.join(IMAGES_DIR, 'Sground1.png'))  # placeholder - replace with actual music file
    pygame.mixer.music.set_volume(0.3)
    pygame.mixer.music.play(-1, 0.0)
except:
    pass

try:
    jump_fx = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, 'jump1.mp3'))  # replace with your sound file
    jump_fx.set_volume(1)
except:
    jump_fx = None

try:
    death_fx = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, 'death.mp3'))  # replace with your sound file
    death_fx.set_volume(1)
except:
    death_fx = None

# game variables
SCROLL_THRESH = 200
GRAVITY = 1
MAX_PLATFORMS = 10
scroll = 0
bg_scroll = 0
game_over = False
score = 0
fade_counter = 0


if os.path.exists(SCORE_FILE):
    with open(SCORE_FILE, 'r') as file:
        high_score = int(file.read())
else:
    high_score = 0

# colours
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PANEL = (153, 217, 234)

# font
font_small = pygame.font.SysFont('Lucida Sans', 20)
font_big = pygame.font.SysFont('Lucida Sans', 24)

# load images - USING YOUR FILES
jumpy_image = pygame.image.load(os.path.join(IMAGES_DIR, 'char1.png')).convert_alpha()
bg_image = pygame.image.load(os.path.join(IMAGES_DIR, 'background.png')).convert_alpha()
platform_image = pygame.image.load(os.path.join(IMAGES_DIR, 'ground.png')).convert_alpha()

# function for displaying text to the screen
def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))

# draw panel info
def draw_panel():
    pygame.draw.rect(screen, PANEL, (0, 0, SCREEN_WIDTH, 30))
    pygame.draw.line(screen, WHITE, (0, 30), (SCREEN_WIDTH, 30), 2)
    draw_text('SCORE: ' + str(score), font_small, WHITE, 0, 0)

# function for drawing bg
def draw_bg(bg_scroll):
    screen.blit(bg_image, (0, 0 + bg_scroll))
    screen.blit(bg_image, (0, -600 + bg_scroll))

# player class
class Player():
    def __init__(self, x, y):
        self.image = pygame.transform.scale(jumpy_image, (60, 60))
        self.width = 25
        self.height = 40
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.center = (x, y)
        self.vel_y = 0
        self.flip = False

    def move(self):
        # reset variable
        scroll = 0
        dx = 0
        dy = 0

        # process key presses
        key = pygame.key.get_pressed()
        if key[pygame.K_a] or key[pygame.K_LEFT]:
            dx = -10
            self.flip = True
        if key[pygame.K_d] or key[pygame.K_RIGHT]:
            dx = 10
            self.flip = False

        # gravity
        self.vel_y += GRAVITY
        dy += self.vel_y

        # screen limit for player
        if self.rect.left + dx < 0:
            dx = -self.rect.left
        if self.rect.right + dx > SCREEN_WIDTH:
            dx = SCREEN_WIDTH - self.rect.right

        # check collision with platforms
        for platform in platform_group:
            # collision in y direction
            if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                # check if above platform
                if self.rect.bottom < platform.rect.centery:
                    if self.vel_y > 0:
                        self.rect.bottom = platform.rect.top
                        dy = 0
                        self.vel_y = -18
                        if jump_fx:
                            jump_fx.play()

        # check if player has bounced to the top of the screen
        if self.rect.top <= SCROLL_THRESH:
            if self.vel_y < 0:
                scroll = -dy

        # update rectangle position
        self.rect.x += dx
        self.rect.y += dy + scroll

        # update mask
        self.mask = pygame.mask.from_surface(self.image)

        return scroll

    def draw(self):
        screen.blit(pygame.transform.flip(self.image, self.flip, False), (self.rect.x - 12, self.rect.y - 5))

# platform class
class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, moving):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.transform.scale(platform_image, (width, 50))
        self.moving = moving
        self.move_counter = random.randint(0, 50)
        self.direction = random.choice([-1, 1])
        self.speed = random.randint(1, 2)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def update(self, scroll):
        # moving platform side to side
        if self.moving == True:
            self.move_counter += 1
            self.rect.x += self.direction * self.speed

        # change platform direction if it has moved fully or hit a wall
        if self.move_counter >= 100 or self.rect.left < 0 or self.rect.right > SCREEN_WIDTH:
            self.direction *= -1
            self.move_counter = 0

        # update vertical position
        self.rect.y += scroll

        # check if platform has gone off the screen
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

# player instance
jumpy = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150)

# create sprite groups
platform_group = pygame.sprite.Group()

# create starting platforms
platform = Platform(SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT - 50, 100, False)
platform_group.add(platform)

# game loop
run = True
while run:

    clock.tick(FPS)

    if game_over == False:
        scroll = jumpy.move()

        # draw bg
        bg_scroll += scroll
        if bg_scroll >= 600:
            bg_scroll = 0
        draw_bg(bg_scroll)

        # generate platforms
        if len(platform_group) < MAX_PLATFORMS:
            p_w = random.randint(40, 60)
            p_x = random.randint(0, SCREEN_WIDTH - p_w)
            p_y = platform.rect.y - random.randint(80, 120)
            p_type = random.randint(1, 2)
            if p_type == 1 and score > 500:
                p_moving = True
            else:
                p_moving = False
            platform = Platform(p_x, p_y, p_w, p_moving)
            platform_group.add(platform)

        # update platforms
        platform_group.update(scroll)

        # update score
        if scroll > 0:
            score += scroll

        # draw line at previous high score
        pygame.draw.line(screen, WHITE, (0, score - high_score + SCROLL_THRESH), (SCREEN_WIDTH, score - high_score + SCROLL_THRESH), 3)
        draw_text('HIGH SCORE', font_small, WHITE, SCREEN_WIDTH - 130, score - high_score + SCROLL_THRESH)

        # draw sprites
        platform_group.draw(screen)
        jumpy.draw()

        # draw panel
        draw_panel()

        # check game over
        if jumpy.rect.top > SCREEN_HEIGHT:
            game_over = True
            if death_fx:
                death_fx.play()

    else:
        if fade_counter < SCREEN_WIDTH:
            fade_counter += 5
            for y in range(0, 6, 2):
                pygame.draw.rect(screen, BLACK, (0, y * 100, fade_counter, 100))
                pygame.draw.rect(screen, BLACK, (SCREEN_WIDTH - fade_counter, (y + 1) * 100, SCREEN_WIDTH, 100))
        else:
            draw_text('GAME OVER!', font_big, WHITE, 130, 200)
            draw_text('SCORE: ' + str(score), font_big, WHITE, 130, 250)
            draw_text('PRESS SPACE TO PLAY AGAIN', font_big, WHITE, 40, 300)
            draw_text('Katang*han', font_big, WHITE, 120, 350)
            # update high score
            if score > high_score:
                high_score = score
                with open(SCORE_FILE, 'w') as file:
                    file.write(str(high_score))
            key = pygame.key.get_pressed()
            if key[pygame.K_SPACE]:
                # reset variable
                game_over = False
                score = 0
                scroll = 0
                fade_counter = 0
                # reposition player
                jumpy.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150)
                # reset platforms
                platform_group.empty()
                # create starting platform
                platform = Platform(SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT - 50, 100, False)
                platform_group.add(platform)

    # event handler
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            # update high score
            if score > high_score:
                high_score = score
                with open(SCORE_FILE, 'w') as file:
                    file.write(str(high_score))
            run = False

    # update display
    pygame.display.update()

pygame.quit()
