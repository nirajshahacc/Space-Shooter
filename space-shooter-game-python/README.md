# Orbit Watch · Space Shooter

A small 2D arcade game written in Python with Pygame. Defend the bottom of the screen as the opposing ships speed up. The planet, rings, starfield, ships and particles are drawn in code. No downloaded art, audio files or network access are needed to play.

## Windows setup

Install 64-bit Python 3.12 with the Python launcher. Open PowerShell in this repository and run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe game.py
```

This creates an isolated environment. Using its interpreter directly avoids PowerShell activation restrictions. If py is unavailable, use your installed Python 3.12 executable for the first command. If Pygame is missing, rerun the install command with the same interpreter you use to launch the game.

## Controls

| Key | Action |
| --- | --- |
| Enter | Start or restart after game over |
| Arrow keys or WASD | Move in eight directions |
| Hold Space | Fire repeatedly |
| P | Pause or resume |
| Esc | Quit |

You begin with three lives. Each destroyed enemy earns 10 points. A collision or an enemy escaping below the screen costs a life. A cyan ring gives brief protection after a hit. Enemies move and spawn faster as your score increases. Losing focus pauses play.

## How it works

- `game.py` contains Game for the rules, View for drawing, and main for keyboard events and the frame loop. Each frame uses elapsed seconds to calculate movement. The window scales to fit smaller displays.
- `test_game.py` checks movement, pause, scoring, collision protection, missed enemies, restart and rendering.
- `requirements.txt` pins Pygame 2.6.1. Python 3.12 is the tested interpreter.
- `.gitignore` excludes generated files. LICENSE covers the original source.

Run `.\.venv\Scripts\python.exe -m unittest -v` to check the game. For a manual test, start, fire, pause and resume. Let three enemies through several seconds apart. Press Enter on the game-over screen and verify that your lives and score reset.

## Screenshots and future work

Press Win + Shift + S during a real game to capture the play area. Save it as docs/gameplay.png and link it here after adding the image. Possible extensions include a saved high score, new enemy patterns and alternate control bindings.

MIT license. Pygame retains its own license.
