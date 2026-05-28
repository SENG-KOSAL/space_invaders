import pygame
import random

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1)

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

PLAYER_WIDTH = 50
PLAYER_HEIGHT = 30
PLAYER_SPEED = 5
PLAYER_Y = SCREEN_HEIGHT - 60

BULLET_WIDTH = 4
BULLET_HEIGHT = 12
BULLET_SPEED = 8

ENEMY_WIDTH = 40
ENEMY_HEIGHT = 28
ENEMY_BASE_SPEED = 0.7
ENEMY_DROP = 12
ENEMY_COLS = 8
ENEMY_ROWS = 4

ENEMY_BULLET_WIDTH = 8
ENEMY_BULLET_HEIGHT = 8
ENEMY_BULLET_SPEED = 4

EXPLOSION_FRAME_DELAY = 5

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Invaders")
clock = pygame.time.Clock()
font_small = pygame.font.SysFont("monospace", 22)
font_big = pygame.font.SysFont("monospace", 48)


def load_image(path, w, h):
    try:
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, (w, h))
    except:
        return None

def load_image_noscale(path):
    try:
        return pygame.image.load(path).convert_alpha()
    except:
        return None

def load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except:
        return None

player_img = load_image("assets/images/spaceship.png", PLAYER_WIDTH, PLAYER_HEIGHT)
bullet_img = load_image("assets/images/bullet.png", BULLET_WIDTH, BULLET_HEIGHT)
alien_bullet_img = load_image("assets/images/alien_bullet.png", ENEMY_BULLET_WIDTH, ENEMY_BULLET_HEIGHT)
bg_img = load_image("assets/images/bg.png", SCREEN_WIDTH, SCREEN_HEIGHT)

alien_images = []
for i in range(1, 6):
    alien_images.append(load_image(f"assets/images/alien{i}.png", ENEMY_WIDTH, ENEMY_HEIGHT))

exp_frames = []
for i in range(1, 6):
    exp_frames.append(load_image_noscale(f"assets/images/exp{i}.png"))

shoot_sound = load_sound("assets/sounds/laser.wav")
enemy_hit_sound = load_sound("assets/sounds/explosion.wav")
player_hit_sound = load_sound("assets/sounds/explosion2.wav")


class Player:
    def __init__(self):
        self.rect = pygame.Rect(SCREEN_WIDTH // 2 - PLAYER_WIDTH // 2, PLAYER_Y, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.speed = PLAYER_SPEED
        self.lives = 3
        self.invulnerable = 0

    def move_left(self):
        self.rect.x = max(0, self.rect.x - self.speed)

    def move_right(self):
        self.rect.x = min(SCREEN_WIDTH - PLAYER_WIDTH, self.rect.x + self.speed)

    def draw(self):
        if self.invulnerable > 0:
            if (self.invulnerable // 5) % 2 == 0:
                if player_img:
                    screen.blit(player_img, self.rect)
                else:
                    pygame.draw.rect(screen, GREEN, self.rect)
            self.invulnerable -= 1
        else:
            if player_img:
                screen.blit(player_img, self.rect)
            else:
                pygame.draw.rect(screen, GREEN, self.rect)
        if not player_img:
            pygame.draw.rect(screen, GREEN, (self.rect.x + 15, self.rect.y - 10, 20, 10))

    def shoot(self):
        return Bullet(self.rect.centerx - BULLET_WIDTH // 2, self.rect.top)


class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, BULLET_WIDTH, BULLET_HEIGHT)

    def update(self):
        self.rect.y -= BULLET_SPEED

    def draw(self):
        if bullet_img:
            screen.blit(bullet_img, self.rect)
        else:
            pygame.draw.rect(screen, WHITE, self.rect)

    def off_screen(self):
        return self.rect.bottom < 0


class Enemy:
    def __init__(self, x, y, image=None):
        self.rect = pygame.Rect(x, y, ENEMY_WIDTH, ENEMY_HEIGHT)
        self.alive = True
        self.image = image

    def draw(self):
        if self.alive:
            if self.image:
                screen.blit(self.image, self.rect)
            else:
                pygame.draw.rect(screen, RED, self.rect)
                pygame.draw.rect(screen, (200, 0, 0), (self.rect.x + 5, self.rect.y + 5, 30, 18))

    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy


class EnemyBullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(0, 0, ENEMY_BULLET_WIDTH, ENEMY_BULLET_HEIGHT)
        self.rect.centerx = x
        self.rect.top = y

    def update(self):
        self.rect.y += ENEMY_BULLET_SPEED

    def draw(self):
        if alien_bullet_img:
            screen.blit(alien_bullet_img, self.rect)
        else:
            pygame.draw.rect(screen, RED, self.rect)

    def off_screen(self):
        return self.rect.top > SCREEN_HEIGHT


class Explosion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.frame = 0
        self.timer = 0
        self.done = False

    def update(self):
        self.timer += 1
        if self.timer >= EXPLOSION_FRAME_DELAY:
            self.timer = 0
            self.frame += 1
            if self.frame >= len(exp_frames):
                self.done = True

    def draw(self):
        if not self.done and self.frame < len(exp_frames) and exp_frames[self.frame]:
            img = exp_frames[self.frame]
            rect = img.get_rect(center=(self.x, self.y))
            screen.blit(img, rect)


class EnemyGroup:
    def __init__(self, wave=1):
        self.enemies = []
        self.direction = 1
        self.speed = ENEMY_BASE_SPEED + (wave - 1) * 0.1
        self.shoot_chance = 0.002 + (wave - 1) * 0.0005
        self.create_grid()

    def create_grid(self):
        self.enemies = []
        for row in range(ENEMY_ROWS):
            img = alien_images[row % len(alien_images)] if alien_images[row % len(alien_images)] else None
            for col in range(ENEMY_COLS):
                x = 60 + col * (ENEMY_WIDTH + 18)
                y = 40 + row * (ENEMY_HEIGHT + 15)
                self.enemies.append(Enemy(x, y, img))

    def update(self):
        hit_edge = False
        for enemy in self.enemies:
            if enemy.alive:
                if enemy.rect.right >= SCREEN_WIDTH - 15 or enemy.rect.left <= 15:
                    hit_edge = True
                    break

        if hit_edge:
            self.direction *= -1
            for enemy in self.enemies:
                if enemy.alive:
                    enemy.move(0, ENEMY_DROP)

        for enemy in self.enemies:
            if enemy.alive:
                enemy.move(self.speed * self.direction, 0)

    def draw(self):
        for enemy in self.enemies:
            enemy.draw()

    def get_alive_count(self):
        return sum(1 for e in self.enemies if e.alive)

    def get_bottom_y(self):
        bottom = 0
        for enemy in self.enemies:
            if enemy.alive and enemy.rect.bottom > bottom:
                bottom = enemy.rect.bottom
        return bottom

    def get_shots(self):
        shots = []
        for enemy in self.enemies:
            if enemy.alive and random.random() < self.shoot_chance:
                shots.append(EnemyBullet(enemy.rect.centerx, enemy.rect.bottom))
        return shots


def draw_text(text, font, color, x, y):
    surface = font.render(text, True, color)
    rect = surface.get_rect(center=(x, y))
    screen.blit(surface, rect)


def game_loop():
    player = Player()
    bullets = []
    enemy_bullets = []
    explosions = []
    enemies = EnemyGroup(wave=1)
    wave = 1
    score = 0
    game_over = False
    won = False
    running = True

    while running:
        clock.tick(FPS)
        if bg_img:
            screen.blit(bg_img, (0, 0))
        else:
            screen.fill(BLACK)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not game_over:
                    bullets.append(player.shoot())
                    if shoot_sound: shoot_sound.play()
                if event.key == pygame.K_r and game_over:
                    player = Player()
                    bullets = []
                    enemy_bullets = []
                    explosions = []
                    enemies = EnemyGroup(wave=1)
                    wave = 1
                    score = 0
                    game_over = False
                    won = False
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return

        if not game_over:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                player.move_left()
            if keys[pygame.K_RIGHT]:
                player.move_right()

            for bullet in bullets[:]:
                bullet.update()
                if bullet.off_screen():
                    bullets.remove(bullet)

            enemies.update()

            for bullet in bullets[:]:
                for enemy in enemies.enemies:
                    if enemy.alive and bullet.rect.colliderect(enemy.rect):
                        enemy.alive = False
                        bullets.remove(bullet)
                        explosions.append(Explosion(enemy.rect.centerx, enemy.rect.centery))
                        score += 100
                        if enemy_hit_sound: enemy_hit_sound.play()
                        break

            enemy_bullets.extend(enemies.get_shots())
            for eb in enemy_bullets[:]:
                eb.update()
                if eb.off_screen():
                    enemy_bullets.remove(eb)
                elif eb.rect.colliderect(player.rect) and player.invulnerable <= 0:
                    enemy_bullets.remove(eb)
                    player.lives -= 1
                    player.invulnerable = 60
                    explosions.append(Explosion(player.rect.centerx, player.rect.centery))
                    if player_hit_sound: player_hit_sound.play()
                    if player.lives <= 0:
                        game_over = True

            for enemy in enemies.enemies:
                if enemy.alive:
                    if enemy.rect.colliderect(player.rect):
                        player.lives -= 1
                        player.invulnerable = 60
                        explosions.append(Explosion(player.rect.centerx, player.rect.centery))
                        enemies = EnemyGroup(wave=wave)
                        enemy_bullets = []
                        if player_hit_sound: player_hit_sound.play()
                        break
                    if enemy.rect.bottom >= SCREEN_HEIGHT - 60:
                        player.lives -= 1
                        player.invulnerable = 60
                        explosions.append(Explosion(player.rect.centerx, player.rect.centery))
                        enemies = EnemyGroup(wave=wave)
                        enemy_bullets = []
                        if player_hit_sound: player_hit_sound.play()
                        break

            if player.lives <= 0 and not game_over:
                game_over = True

            for exp in explosions[:]:
                exp.update()
                if exp.done:
                    explosions.remove(exp)

            if enemies.get_alive_count() == 0:
                wave += 1
                enemies = EnemyGroup(wave=wave)
                enemy_bullets = []
                score += 500

        player.draw()
        for bullet in bullets:
            bullet.draw()
        for eb in enemy_bullets:
            eb.draw()
        enemies.draw()
        for exp in explosions:
            exp.draw()

        draw_text(f"Score: {score}", font_small, WHITE, 100, 15)
        draw_text(f"Lives: {player.lives}", font_small, WHITE, SCREEN_WIDTH - 100, 15)
        draw_text(f"Wave: {wave}", font_small, WHITE, SCREEN_WIDTH // 2, 15)

        if game_over:
            draw_text("GAME OVER", font_big, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30)
            draw_text(f"Final Score: {score}", font_small, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20)
            draw_text("Press R to restart  |  ESC to quit", font_small, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60)

        pygame.display.flip()


if __name__ == "__main__":
    game_loop()
