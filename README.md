# Super Mario Game 

A 2D side-scrolling platformer game made in Python, inspired by classic platform games. Run, jump, collect coins, stomp enemies and reach the flag to finish each level.

## Features

- Smooth movement with acceleration, friction and gravity
- Variable jump height (hold jump to go higher)
- Enemies that patrol and turn at walls and ledges; stomp them from above
- Coins, score, lives and a scrolling camera
- Title screen, pause menu, game over and level complete screens
- Multiple levels loaded from text files
- High score saved between sessions
- Sprite animations and sound effects (with placeholder graphics if no art is added)

## Tech Stack

| Area | Tool |
|---|---|
| Language | Python 3.12+ |
| Game library | Pygame-ce (window, drawing, input, sound, timing) |
| Level data | Plain text files (`levels/`) |
| Save data | JSON (`highscore.json`) |
| Art and sound | Kenney.nl assets, jsfxr for sound effects |
| Editor | VS Code with the Python extension |
| Version control | Git and GitHub |
| Packaging (optional) | PyInstaller |

## Installation

1. Install Python 3.12 or newer from [python.org](https://www.python.org/).
2. Open a terminal in the project folder.
3. (Optional) Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # Mac/Linux
   ```
4. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the game:
   ```bash
   python main.py
   ```

On Windows, use `py` instead of `python` if `python` isn't recognised. On Mac, use `python3`.

## Controls

| Key | Action |
|---|---|
| Left / Right or A / D | Move |
| Space, Up or W | Jump (hold for a higher jump) |
| P or Esc | Pause / resume |
| Q (while paused) | Quit to title screen |
| R | Retry level after losing a life |
| Enter | Start game / next level / back to title |

## Project Structure

```
platformer/
├── main.py            # Game class: game loop, states, scoring, drawing
├── sprites.py         # Player, Enemy, Tile, Coin and Flag classes
├── settings.py        # Screen size, physics values, colours, file paths
├── requirements.txt   # Python packages needed
├── levels/            # level1.txt, level2.txt, ...
└── assets/            # images, plus sounds/ and player/ subfolders
```

## Making Levels

Levels are text files in the `levels` folder. Each character is one tile:

| Character | Meaning |
|---|---|
| `G` | Ground |
| `B` | Brick |
| `C` | Coin |
| `E` | Enemy |
| `P` | Player start |
| `F` | Flag (level end) |
| space | Empty |

Name new levels `level3.txt`, `level4.txt` and so on. The game finds them automatically.

## Credits

- Graphics: [Kenney.nl](https://kenney.nl) (CC0)
- Sound effects: made with [jsfxr](https://sfxr.me)
