# main.py - run this file to play:  python main.py
import json
import os
import sys
import pygame
from settings import *
from sprites import Tile, Coin, Flag, Player, Enemy


# ---------- STEP 4: loading sounds ----------
def load_sound(name, volume=0.5):
    """Load assets/sounds/<name>. Returns None if the file is missing, so the game still runs."""
    try:
        sound = pygame.mixer.Sound(os.path.join(ASSET_DIR, "sounds", name))
        sound.set_volume(volume)
        return sound
    except (FileNotFoundError, pygame.error):
        return None


# ---------- STEP 7: saving and loading the high score ----------
def load_high_score():
    try:
        with open(HIGHSCORE_FILE) as f:
            return json.load(f)["high_score"]
    except (FileNotFoundError, KeyError, json.JSONDecodeError):
        return 0          # first time playing, or the file is broken


def save_high_score(score):
    with open(HIGHSCORE_FILE, "w") as f:
        json.dump({"high_score": score}, f)


# ---------- STEP 6: loading levels from text files ----------
def level_path(number):
    return os.path.join(LEVEL_DIR, f"level{number}.txt")


def read_level_file(number):
    with open(level_path(number)) as f:
        lines = [line.rstrip("\n") for line in f]
    width = max(len(line) for line in lines)
    return [line.ljust(width) for line in lines]     # pad short lines with spaces


class Game:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 512)    # small buffer = less sound delay
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)

        self.sounds = {
            "jump": load_sound("jump.wav"),
            "coin": load_sound("coin.wav"),
            "stomp": load_sound("stomp.wav"),
            "hurt": load_sound("hurt.wav"),
            "win": load_sound("win.wav"),
        }
        music = os.path.join(ASSET_DIR, "sounds", "music.ogg")
        if os.path.exists(music):
            pygame.mixer.music.load(music)
            pygame.mixer.music.set_volume(0.3)
            pygame.mixer.music.play(-1)              # -1 = loop forever

        self.high_score = load_high_score()
        self.state = "title"                         # STEP 5: title / playing / paused / dead / won / game_over / finished
        self.new_game()

    def play(self, name):
        if self.sounds.get(name):
            self.sounds[name].play()

    def new_game(self):
        self.lives = 3
        self.score = 0
        self.level_number = 1
        self.load_level()

    def load_level(self):
        level_map = read_level_file(self.level_number)
        self.tiles = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.flags = pygame.sprite.Group()
        self.level_width = len(level_map[0]) * TILE_SIZE
        self.camera_x = 0
        self.level_start_score = self.score          # so retrying a level doesn't keep its coins

        for row, line in enumerate(level_map):
            for col, char in enumerate(line):
                x, y = col * TILE_SIZE, row * TILE_SIZE
                if char == "G":
                    self.tiles.add(Tile(x, y, "ground.png", GROUND))
                elif char == "B":
                    self.tiles.add(Tile(x, y, "brick.png", BRICK))
                elif char == "C":
                    self.coins.add(Coin(x, y))
                elif char == "E":
                    self.enemies.add(Enemy(x, y))
                elif char == "F":
                    self.flags.add(Flag(x, y))
                elif char == "P":
                    self.player = Player(x, y)

    # ---------- the game loop: input -> update -> draw ----------
    def run(self):
        while True:
            dt = min(self.clock.tick(FPS) / 1000, 1 / 30)   # seconds since last frame (capped)
            self.handle_events()
            if self.state == "playing":
                self.update(dt)
            self.draw()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                # STEP 5: what each key does depends on the current state
                if self.state == "title":
                    if event.key == pygame.K_RETURN:
                        self.state = "playing"

                elif self.state == "playing":
                    if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                        if self.player.jump():
                            self.play("jump")
                    elif event.key in (pygame.K_p, pygame.K_ESCAPE):
                        self.state = "paused"

                elif self.state == "paused":
                    if event.key in (pygame.K_p, pygame.K_ESCAPE):
                        self.state = "playing"
                    elif event.key == pygame.K_q:
                        self.new_game()
                        self.state = "title"

                elif self.state == "dead" and event.key == pygame.K_r:
                    self.score = self.level_start_score
                    self.load_level()                # retry the same level
                    self.state = "playing"

                elif self.state == "won" and event.key == pygame.K_RETURN:
                    self.level_number += 1
                    self.load_level()
                    self.state = "playing"

                elif self.state in ("game_over", "finished") and event.key == pygame.K_RETURN:
                    self.new_game()
                    self.state = "title"

            if event.type == pygame.KEYUP and self.state == "playing":
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    self.player.cut_jump()

    def update(self, dt):
        self.player.update(dt, self.tiles)
        self.enemies.update(dt, self.tiles)

        # Coins
        collected = pygame.sprite.spritecollide(self.player, self.coins, True)
        if collected:
            self.score += 10 * len(collected)
            self.play("coin")

        # Enemies: stomp from above kills them, otherwise you get hurt
        for enemy in pygame.sprite.spritecollide(self.player, self.enemies, False):
            if self.player.vel.y > 0 and self.player.rect.bottom - enemy.rect.top < 20:
                enemy.kill()
                self.player.vel.y = -JUMP_SPEED * 0.6
                self.score += 50
                self.play("stomp")
            else:
                self.lose_life()
                return

        # Falling off the map
        if self.player.rect.top > SCREEN_HEIGHT:
            self.lose_life()
            return

        # Reaching the flag
        if pygame.sprite.spritecollideany(self.player, self.flags):
            self.play("win")
            if os.path.exists(level_path(self.level_number + 1)):
                self.state = "won"
            else:
                self.state = "finished"
                self.check_high_score()

        # Camera follows player, clamped to level edges
        target = self.player.rect.centerx - SCREEN_WIDTH // 2
        self.camera_x = max(0, min(target, self.level_width - SCREEN_WIDTH))

    def lose_life(self):
        self.play("hurt")
        self.lives -= 1
        if self.lives > 0:
            self.state = "dead"
        else:
            self.state = "game_over"
            self.check_high_score()

    def check_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.score)

    # ---------- drawing ----------
    def draw(self):
        self.screen.fill(SKY)

        if self.state == "title":
            self.centre_text(TITLE, -60, self.big_font)
            self.centre_text("Press ENTER to start", 20)
            self.centre_text(f"High score: {self.high_score}", 70)
            pygame.display.flip()
            return

        for group in (self.tiles, self.coins, self.flags, self.enemies):
            for sprite in group:
                self.screen.blit(sprite.image, sprite.rect.move(-self.camera_x, 0))
        self.screen.blit(self.player.image, self.player.rect.move(-self.camera_x, 0))

        hud = f"Score: {self.score}   Lives: {self.lives}   Level: {self.level_number}   Best: {self.high_score}"
        self.screen.blit(self.font.render(hud, True, WHITE), (16, 12))

        messages = {
            "paused": ("PAUSED", "P to resume, Q to quit to title"),
            "dead": ("Ouch!", "Press R to retry the level"),
            "won": ("LEVEL COMPLETE!", "Press ENTER for the next level"),
            "game_over": ("GAME OVER", f"Score: {self.score}   ENTER for title screen"),
            "finished": ("YOU WIN!", f"Score: {self.score}   ENTER for title screen"),
        }
        if self.state in messages:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))             # see-through dark layer
            self.screen.blit(overlay, (0, 0))
            title, subtitle = messages[self.state]
            self.centre_text(title, -30, self.big_font)
            self.centre_text(subtitle, 30)

        pygame.display.flip()

    def centre_text(self, text, y_offset=0, font=None):
        surf = (font or self.font).render(text, True, WHITE)
        self.screen.blit(surf, surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_offset)))


if __name__ == "__main__":
    Game().run()
