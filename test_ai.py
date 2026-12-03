"""Tests for the computer opponent."""
from ai import AI_DEAD_ZONE, AI_STEP, AI_TRACK_X, ai_direction
from game_logic import PADDLE_STEP, RIGHT_X, Ball, Paddle


def make_paddle(y: float = 0.0) -> Paddle:
    return Paddle(RIGHT_X, y)


def test_ai_is_slower_than_a_human_paddle():
    assert AI_STEP < PADDLE_STEP


def test_ai_moves_up_towards_a_high_ball():
    ball = Ball(AI_TRACK_X + 1, 120, dx=7)
    assert ai_direction(ball, make_paddle(0)) == 1


def test_ai_moves_down_towards_a_low_ball():
    ball = Ball(AI_TRACK_X + 1, -120, dx=7)
    assert ai_direction(ball, make_paddle(0)) == -1


def test_ai_ignores_small_differences():
    ball = Ball(AI_TRACK_X + 1, AI_DEAD_ZONE - 1, dx=7)
    assert ai_direction(ball, make_paddle(0)) == 0


def test_ai_does_not_track_a_ball_that_is_still_far_away():
    ball = Ball(AI_TRACK_X - 1, 120, dx=7)
    assert ai_direction(ball, make_paddle(0)) == 0


def test_ai_returns_to_the_centre_when_the_ball_moves_away():
    ball = Ball(0, 120, dx=-7)
    assert ai_direction(ball, make_paddle(100)) == -1
    assert ai_direction(ball, make_paddle(-100)) == 1
    assert ai_direction(ball, make_paddle(0)) == 0


def test_ai_dead_zone_can_be_overridden():
    ball = Ball(AI_TRACK_X + 1, 5, dx=7)
    assert ai_direction(ball, make_paddle(0), dead_zone=2) == 1
