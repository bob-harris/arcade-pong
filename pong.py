"""Arcade Pong: the turtle window, keyboard controls and game loop.

All the rules live in game_logic.py. This module only draws the state and
translates key presses into paddle movements.
"""
from __future__ import annotations

import turtle

from ai import AI_STEP, ai_direction
from game_logic import (
    BALL_SIZE, HEIGHT, LEFT_X, PADDLE_HEIGHT, PADDLE_STEP, PADDLE_WIDTH,
    RIGHT_X, TOP, WIDTH, GameState,
)
from storage import BEST_FILE, load_best_rally, save_best_rally

FRAME_MS = 16  # about 60 frames per second
MOVE_KEYS = {"w", "s", "Up", "Down"}
COMMAND_KEYS = {"space", "r", "c"}


def _make_turtle(shape: str = "square", color: str = "white",
                 stretch: tuple[float, float] = (1, 1),
                 hidden: bool = False) -> turtle.Turtle:
    pen = turtle.Turtle()
    pen.shape(shape)
    pen.color(color)
    pen.penup()
    pen.speed(0)
    pen.shapesize(*stretch)
    if hidden:
        pen.hideturtle()
    return pen


class PongGame:
    def __init__(self, best_path: str = BEST_FILE) -> None:
        self.state = GameState()
        self.best_path = best_path
        self.best_rally = load_best_rally(best_path)
        self.paused = False
        self.computer = False
        self.pressed: set[str] = set()

        self.screen = turtle.Screen()
        self.screen.title("Arcade Pong")
        self.screen.setup(WIDTH, HEIGHT)
        self.screen.bgcolor("black")
        self.screen.tracer(0)

        self._draw_court()
        paddle_stretch = (PADDLE_HEIGHT / 20, PADDLE_WIDTH / 20)
        self.left_pen = _make_turtle(color="#4ecdc4", stretch=paddle_stretch)
        self.right_pen = _make_turtle(color="#ff6b6b", stretch=paddle_stretch)
        self.ball_pen = _make_turtle()
        self.ball_pen.shapesize(BALL_SIZE / 20, BALL_SIZE / 20)
        self.text_pen = _make_turtle(hidden=True)
        self.status_pen = _make_turtle(color="gray", hidden=True)

        self._bind_keys()
        self._draw()
        self.screen.ontimer(self._loop, FRAME_MS)

    def _draw_court(self) -> None:
        pen = _make_turtle(color="#3a3a3a", hidden=True)
        pen.pensize(2)
        left, right = -WIDTH / 2 + 10, WIDTH / 2 - 10
        pen.goto(left, -TOP)
        pen.pendown()
        pen.goto(right, -TOP)
        pen.goto(right, TOP)
        pen.goto(left, TOP)
        pen.goto(left, -TOP)
        pen.penup()

        pen.color("#555555")
        y = -TOP
        while y < TOP:
            pen.goto(0, y)
            pen.pendown()
            pen.goto(0, min(y + 10, TOP))
            pen.penup()
            y += 20

    def _bind_keys(self) -> None:
        self.screen.listen()
        for key in MOVE_KEYS:
            self.screen.onkeypress(lambda key=key: self._press(key), key)
            self.screen.onkey(lambda key=key: self._release(key), key)
        # Commands fire on release so holding the key does not toggle repeatedly.
        for key in COMMAND_KEYS:
            self.screen.onkey(lambda key=key: self._press(key), key)

    def _press(self, key: str) -> None:
        if key == "space":
            self.paused = not self.paused
            return
        if key == "r":
            self.state.reset_match()
            self.paused = False
            return
        if key == "c":
            self.computer = not self.computer
            self.pressed.clear()
            return
        if key in MOVE_KEYS:
            self.pressed.add(key)

    def _release(self, key: str) -> None:
        self.pressed.discard(key)

    def _move_paddles(self) -> None:
        if "w" in self.pressed:
            self.state.move_paddle("left", PADDLE_STEP)
        if "s" in self.pressed:
            self.state.move_paddle("left", -PADDLE_STEP)
        if self.computer:
            direction = ai_direction(self.state.ball, self.state.right)
            if direction:
                self.state.move_paddle("right", direction * AI_STEP)
        else:
            if "Up" in self.pressed:
                self.state.move_paddle("right", PADDLE_STEP)
            if "Down" in self.pressed:
                self.state.move_paddle("right", -PADDLE_STEP)

    def _save_record(self) -> None:
        if self.state.best_rally > self.best_rally:
            self.best_rally = self.state.best_rally
            try:
                save_best_rally(self.best_rally, self.best_path)
            except OSError as error:
                print(f"Warning: could not save the record: {error}")

    def _loop(self) -> None:
        if not self.paused and self.state.winner is None:
            self._move_paddles()
            event = self.state.update()
            if event in ("point", "win"):
                self._save_record()
        self._draw()
        # Keep the loop alive after a win so that pressing R can restart.
        self.screen.ontimer(self._loop, FRAME_MS)

    def _draw(self) -> None:
        self.left_pen.goto(self.state.left.x, self.state.left.y)
        self.right_pen.goto(self.state.right.x, self.state.right.y)
        self.ball_pen.goto(self.state.ball.x, self.state.ball.y)

        self.text_pen.clear()
        self.text_pen.goto(0, TOP - 45)
        self.text_pen.write(self.state.score_text, align="center",
                            font=("Courier", 32, "bold"))

        self.status_pen.clear()
        self.status_pen.goto(-WIDTH / 2 + 20, TOP - 35)
        mode = "CPU" if self.computer else "2 players"
        self.status_pen.write(f"Best rally: {self.best_rally}   Mode: {mode} (C)",
                              align="left", font=("Courier", 12, "normal"))
        self.status_pen.goto(0, -TOP + 30)
        if self.state.winner:
            message = f"{self.state.winner.upper()} WINS! Press R to restart"
        elif self.paused:
            message = "PAUSED - press SPACE to continue"
        else:
            message = ("W/S  -  UP/DOWN or CPU (C)    "
                       "SPACE: pause    R: restart")
        self.status_pen.write(message, align="center",
                              font=("Courier", 14, "normal"))

        self.screen.update()


def main() -> None:
    PongGame()
    turtle.done()


if __name__ == "__main__":
    main()
