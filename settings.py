# settings.py - all the numbers you'll want to tweak live here
import os

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FPS = 60
TILE_SIZE = 48
TITLE = "My Platformer"

# Physics (pixels per second / pixels per second squared)
GRAVITY = 2200
MOVE_ACCEL = 2600
MAX_RUN_SPEED = 330
FRICTION = 2400
JUMP_SPEED = 820
JUMP_CUT = 0.45          # releasing jump early multiplies upward speed by this
MAX_FALL_SPEED = 1100

# Colours (placeholder art until you add sprites)
SKY = (107, 140, 255)
GROUND = (181, 101, 29)
BRICK = (200, 76, 12)
PLAYER = (220, 30, 30)
ENEMY = (120, 70, 20)
COIN = (255, 215, 0)
FLAG = (40, 200, 70)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Files and folders
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")
LEVEL_DIR = os.path.join(BASE_DIR, "levels")
HIGHSCORE_FILE = os.path.join(BASE_DIR, "highscore.json")

# Animation
ANIM_SPEED = 10          # frames per second for sprite animations
