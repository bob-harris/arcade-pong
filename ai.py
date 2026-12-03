"""Simple computer opponent for the right paddle.

The CPU does not read the whole future: it starts reacting only when the ball
enters its half and moves towards it, returns to the centre while the ball is
going away, and moves slower than a human paddle. That keeps it competitive
but beatable with angled shots.
"""
from __future__ import annotations

from game_logic import Ball, Paddle

AI_STEP = 5
AI_TRACK_X = 100
AI_DEAD_ZONE = 15


def ai_direction(ball: Ball, paddle: Paddle,
                 dead_zone: float = AI_DEAD_ZONE) -> int:
    """Return -1 (down), 0 (stay) or 1 (up) for the CPU paddle."""
    tracking = ball.dx > 0 and ball.x >= AI_TRACK_X
    target = ball.y if tracking else 0.0
    difference = target - paddle.y
    if abs(difference) <= dead_zone:
        return 0
    return 1 if difference > 0 else -1
