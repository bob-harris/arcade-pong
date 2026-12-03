"""Pure game logic for Arcade Pong. No turtle, no screen, no I/O.

Keeping this module independent of the graphics library means the rules can be
tested with pytest in a terminal (and in CI, where there is no display).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

WIDTH = 800
HEIGHT = 600
TOP = HEIGHT / 2 - 10
BOTTOM = -TOP
LEFT_X = -350
RIGHT_X = 350
PADDLE_WIDTH = 20
PADDLE_HEIGHT = 100
PADDLE_STEP = 20
BALL_SIZE = 20
BALL_RADIUS = BALL_SIZE / 2
BALL_SPEED = 7
WINNING_SCORE = 7


def clamp(value: float, minimum: float, maximum: float) -> float:
    """Keep a coordinate inside the given range."""
    return max(minimum, min(maximum, value))


@dataclass
class Paddle:
    x: float
    y: float = 0.0

    @property
    def left(self) -> float:
        return self.x - PADDLE_WIDTH / 2

    @property
    def right(self) -> float:
        return self.x + PADDLE_WIDTH / 2

    @property
    def top(self) -> float:
        return self.y + PADDLE_HEIGHT / 2

    @property
    def bottom(self) -> float:
        return self.y - PADDLE_HEIGHT / 2

    def move(self, dy: float) -> None:
        """Move vertically, stopping at the top and bottom walls."""
        limit = TOP - PADDLE_HEIGHT / 2
        self.y = clamp(self.y + dy, -limit, limit)


@dataclass
class Ball:
    x: float = 0.0
    y: float = 0.0
    dx: float = BALL_SPEED
    dy: float = BALL_SPEED

    def move(self) -> None:
        self.x += self.dx
        self.y += self.dy


def collides_with_paddle(ball: Ball, paddle: Paddle) -> bool:
    """Axis-aligned collision between the ball square and the paddle."""
    return (ball.x - BALL_RADIUS <= paddle.right
            and ball.x + BALL_RADIUS >= paddle.left
            and ball.y - BALL_RADIUS <= paddle.top
            and ball.y + BALL_RADIUS >= paddle.bottom)


def bounce_off_paddle(ball: Ball, paddle: Paddle, side: str) -> None:
    """Reverse horizontal direction and add spin from where the ball hit."""
    if side not in ("left", "right"):
        raise ValueError("side must be 'left' or 'right'")
    offset = (ball.y - paddle.y) / (PADDLE_HEIGHT / 2)
    ball.dy = clamp(offset * BALL_SPEED, -BALL_SPEED, BALL_SPEED)
    if abs(ball.dy) < 1:
        ball.dy = BALL_SPEED if ball.dy >= 0 else -BALL_SPEED
    if side == "left":
        ball.dx = abs(ball.dx)
        ball.x = paddle.right + BALL_RADIUS
    else:
        ball.dx = -abs(ball.dx)
        ball.x = paddle.left - BALL_RADIUS


def bounce_off_walls(ball: Ball) -> None:
    """Bounce on the top and bottom edges of the court."""
    if ball.y + BALL_RADIUS > TOP:
        ball.y = TOP - BALL_RADIUS
        ball.dy = -abs(ball.dy)
    elif ball.y - BALL_RADIUS < BOTTOM:
        ball.y = BOTTOM + BALL_RADIUS
        ball.dy = abs(ball.dy)


def point_scored(ball: Ball) -> Optional[str]:
    """Return who scored ('left' or 'right'), or None if the ball is in play."""
    if ball.x - BALL_RADIUS > WIDTH / 2:
        return "left"
    if ball.x + BALL_RADIUS < -WIDTH / 2:
        return "right"
    return None


@dataclass
class GameState:
    left: Paddle = field(default_factory=lambda: Paddle(LEFT_X))
    right: Paddle = field(default_factory=lambda: Paddle(RIGHT_X))
    ball: Ball = field(default_factory=Ball)
    left_score: int = 0
    right_score: int = 0
    rally: int = 0
    best_rally: int = 0
    winner: Optional[str] = None

    def move_paddle(self, side: str, dy: float) -> None:
        if side == "left":
            self.left.move(dy)
        elif side == "right":
            self.right.move(dy)
        else:
            raise ValueError("side must be 'left' or 'right'")

    def reset_ball(self, towards: str = "right") -> None:
        """Put the ball in the centre and serve towards a player."""
        if towards not in ("left", "right"):
            raise ValueError("towards must be 'left' or 'right'")
        self.ball.x = 0.0
        self.ball.y = 0.0
        self.ball.dx = BALL_SPEED if towards == "right" else -BALL_SPEED
        self.ball.dy = BALL_SPEED
        self.rally = 0

    def reset_match(self) -> None:
        self.left_score = 0
        self.right_score = 0
        self.winner = None
        self.left.y = 0.0
        self.right.y = 0.0
        self.reset_ball()

    @property
    def score_text(self) -> str:
        return f"{self.left_score} - {self.right_score}"

    def update(self) -> Optional[str]:
        """Advance one frame. Returns 'point', 'win' or None."""
        if self.winner is not None:
            return None

        self.ball.move()
        bounce_off_walls(self.ball)

        for side, paddle in (("left", self.left), ("right", self.right)):
            heading_towards = ((side == "left" and self.ball.dx < 0)
                               or (side == "right" and self.ball.dx > 0))
            if heading_towards and collides_with_paddle(self.ball, paddle):
                bounce_off_paddle(self.ball, paddle, side)
                self.rally += 1
                self.best_rally = max(self.best_rally, self.rally)
                break

        scored = point_scored(self.ball)
        if scored is None:
            return None

        if scored == "left":
            self.left_score += 1
        else:
            self.right_score += 1

        if self.left_score >= WINNING_SCORE:
            self.winner = "left"
            return "win"
        if self.right_score >= WINNING_SCORE:
            self.winner = "right"
            return "win"

        self.reset_ball(towards="left" if scored == "right" else "right")
        return "point"
