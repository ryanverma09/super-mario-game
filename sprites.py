# sprites.py - the things that live in the game world
import os
from functools import lru_cache
import pygame
from settings import *


# ---------- STEP 2: loading images ----------
@lru_cache(maxsize=None)          # remembers each image so it's only loaded from disk once
def load_image(name, size, fallback_colour):
    """Load assets/<name> scaled to size. If the file is missing, use a coloured block."""
    path = os.path.join(ASSET_DIR, name)
    try:
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(image, size)
    except (FileNotFoundError, pygame.error):
        image = pygame.Surface(size, pygame.SRCALPHA)
        image.fill(fallback_colour)
        pygame.draw.rect(image, BLACK, image.get_rect(), 2)
        return image


class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, image_name, fallback_colour):
        super().__init__()
        self.image = load_image(image_name, (TILE_SIZE, TILE_SIZE), fallback_colour)
        self.rect = self.image.get_rect(topleft=(x, y))


class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = load_image("coin.png", (28, 28), COIN)
        self.rect = self.image.get_rect(center=(x + TILE_SIZE // 2, y + TILE_SIZE // 2))


class Flag(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = load_image("flag.png", (TILE_SIZE, TILE_SIZE), FLAG)
        self.rect = self.image.get_rect(topleft=(x, y))


class Player(pygame.sprite.Sprite):
    SIZE = (36, 46)

    def __init__(self, x, y):
        super().__init__()
        # ---------- STEP 3: animation frames ----------
        # Each state has a list of frames. Add more files to make smoother animations.
        self.animations = {
            "idle": [load_image("player/idle.png", self.SIZE, PLAYER)],
            "run": [load_image(f"player/run{i}.png", self.SIZE, PLAYER) for i in (1, 2)],
            "jump": [load_image("player/jump.png", self.SIZE, PLAYER)],
        }
        self.state = "idle"
        self.frame_index = 0.0
        self.facing_right = True
        self.image = self.animations["idle"][0]

        self.rect = self.image.get_rect(bottomleft=(x, y + TILE_SIZE))
        self.pos = pygame.Vector2(self.rect.topleft)   # float position for smooth movement
        self.vel = pygame.Vector2(0, 0)
        self.on_ground = False

    def jump(self):
        """Returns True if the jump happened (so the game knows to play the sound)."""
        if self.on_ground:
            self.vel.y = -JUMP_SPEED
            return True
        return False

    def cut_jump(self):
        # Variable jump height: let go early = shorter jump
        if self.vel.y < 0:
            self.vel.y *= JUMP_CUT

    def update(self, dt, tiles):
        keys = pygame.key.get_pressed()
        direction = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])

        # Horizontal: accelerate when pressing, apply friction when not
        if direction:
            self.vel.x += direction * MOVE_ACCEL * dt
        elif self.vel.x > 0:
            self.vel.x = max(0, self.vel.x - FRICTION * dt)
        elif self.vel.x < 0:
            self.vel.x = min(0, self.vel.x + FRICTION * dt)
        self.vel.x = max(-MAX_RUN_SPEED, min(MAX_RUN_SPEED, self.vel.x))

        # Move on X, then fix collisions on X
        self.pos.x += self.vel.x * dt
        self.rect.x = round(self.pos.x)
        for tile in pygame.sprite.spritecollide(self, tiles, False):
            if self.vel.x > 0:
                self.rect.right = tile.rect.left
            elif self.vel.x < 0:
                self.rect.left = tile.rect.right
            self.pos.x = self.rect.x
            self.vel.x = 0

        # Gravity, move on Y, then fix collisions on Y
        self.vel.y = min(self.vel.y + GRAVITY * dt, MAX_FALL_SPEED)
        self.pos.y += self.vel.y * dt
        self.rect.y = round(self.pos.y)
        self.on_ground = False
        for tile in pygame.sprite.spritecollide(self, tiles, False):
            if self.vel.y > 0:
                self.rect.bottom = tile.rect.top
                self.on_ground = True
            elif self.vel.y < 0:
                self.rect.top = tile.rect.bottom
            self.pos.y = self.rect.y
            self.vel.y = 0

        self.animate(dt, direction)

    def animate(self, dt, direction):
        # 1. Work out which state we're in
        if not self.on_ground:
            new_state = "jump"
        elif abs(self.vel.x) > 20:
            new_state = "run"
        else:
            new_state = "idle"
        if new_state != self.state:          # restart the animation when the state changes
            self.state = new_state
            self.frame_index = 0.0

        # 2. Move forward through the frames, looping back to the start
        frames = self.animations[self.state]
        self.frame_index = (self.frame_index + ANIM_SPEED * dt) % len(frames)
        image = frames[int(self.frame_index)]

        # 3. Face the way we're moving (images are drawn facing right)
        if direction > 0:
            self.facing_right = True
        elif direction < 0:
            self.facing_right = False
        self.image = image if self.facing_right else pygame.transform.flip(image, True, False)


class Enemy(pygame.sprite.Sprite):
    SPEED = 90
    SIZE = (40, 36)

    def __init__(self, x, y):
        super().__init__()
        self.frames = [load_image(f"enemy{i}.png", self.SIZE, ENEMY) for i in (1, 2)]
        self.frame_index = 0.0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(bottomleft=(x, y + TILE_SIZE))
        self.pos_x = float(self.rect.x)
        self.direction = -1
        self.vel_y = 0

    def update(self, dt, tiles):
        # Walk, turn around at walls
        self.pos_x += self.direction * self.SPEED * dt
        self.rect.x = round(self.pos_x)
        if pygame.sprite.spritecollideany(self, tiles):
            self.direction *= -1
            self.pos_x += self.direction * self.SPEED * dt * 2
            self.rect.x = round(self.pos_x)

        # Look one pixel ahead and below: if there's no floor, turn around
        probe = self.rect.move(self.direction * self.rect.width, 1)
        if not any(t.rect.colliderect(probe) for t in tiles):
            self.direction *= -1

        # Simple gravity
        self.vel_y = min(self.vel_y + GRAVITY * dt, MAX_FALL_SPEED)
        self.rect.y += round(self.vel_y * dt)
        for tile in pygame.sprite.spritecollide(self, tiles, False):
            if self.vel_y > 0:
                self.rect.bottom = tile.rect.top
                self.vel_y = 0

        # Two-frame walking animation
        self.frame_index = (self.frame_index + ANIM_SPEED / 2 * dt) % len(self.frames)
        self.image = self.frames[int(self.frame_index)]
