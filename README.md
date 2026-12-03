# Arcade Pong

[![tests](https://github.com/bob-harris/arcade-pong/actions/workflows/tests.yml/badge.svg)](https://github.com/bob-harris/arcade-pong/actions/workflows/tests.yml)

Classic Pong for two local players, built with Python's standard `turtle`
module. The first player to reach **7 points** wins. The project keeps the game
rules separate from the graphics so the logic can be tested without opening a
window.

## Run it

```bash
python3 pong.py
```

Requires **Python 3.10+** with Tkinter. Tkinter ships with the official Python
installers on macOS and Windows. On Linux you may need to install your
distribution's `python3-tk` package.

## Controls

| Player | Move up | Move down |
| --- | --- | --- |
| Left | `W` | `S` |
| Right | `↑` | `↓` |

| Key | Action |
| --- | --- |
| `Space` | Pause / continue |
| `R` | Restart the match |

## Rules

- The ball bounces off the top and bottom walls.
- Hitting a paddle reverses the ball horizontally and adds spin depending on
  where it hit: the centre sends it straight, the edges send it diagonally.
- A point is scored when the ball passes the opposite side.
- The first player to 7 points wins. Press `R` to play again.
- The longest rally is saved in `best_score.json` and survives restarts.

## Project structure

```text
arcade_pong/
├── game_logic.py       # pure rules: paddles, ball, collisions, score
├── pong.py             # turtle window, drawing, keyboard and game loop
├── storage.py          # validated JSON record with atomic writes
├── test_game_logic.py  # pytest suite for the logic and storage
├── pyproject.toml
├── requirements.txt
└── .github/workflows/tests.yml
```

## Design decisions

- **No third-party runtime dependencies.** Everything uses the Python standard
  library: `turtle`, `dataclasses`, `json`, `pathlib` and `os`.
- **The rules know nothing about `turtle`.** `game_logic.py` can be imported in
  a terminal, so the tests run headless in GitHub Actions.
- **Collision detection** compares the ball's bounding box with each paddle's
  coordinates instead of relying on pixel colours.
- **Frame loop with `screen.ontimer`.** No `while True` blocking the Tkinter
  event loop, so key presses and window events keep working.
- **Atomic saves.** The record is written to a temporary file and renamed with
  `os.replace`, so an interruption cannot leave a half-written JSON.
- **Input state instead of key repeat.** Held keys are tracked in a set and
  applied every frame, which feels smoother than depending on the operating
  system's repeat rate.

## Tests

```bash
pip install -r requirements.txt
pytest -q
```

The suite covers paddle bounds, collisions, spin, wall bounces, scoring, the
winning condition, match resets and the record storage. CI runs it on Python
3.10, 3.11 and 3.12 for every push and pull request.

## Possible next steps

- A simple AI opponent for the right paddle.
- Sound effects and a start menu.
- Power-ups or a two-ball mode.
- An online leaderboard (this would need a backend and an external API).
