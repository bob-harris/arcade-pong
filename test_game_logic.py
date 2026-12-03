"""Tests for the pure Pong logic. Run with: pytest -q"""
import json

import pytest

from game_logic import (
    BALL_RADIUS, BALL_SPEED, BOTTOM, LEFT_X, PADDLE_HEIGHT, PADDLE_STEP,
    RIGHT_X, TOP, WINNING_SCORE, Ball, GameState, Paddle, bounce_off_paddle,
    bounce_off_walls, clamp, collides_with_paddle, point_scored,
)
from storage import load_best_rally, save_best_rally


# --- helpers -----------------------------------------------------------
def make_state() -> GameState:
    return GameState()


# --- paddle ------------------------------------------------------------
def test_paddle_edges():
    paddle = Paddle(LEFT_X)
    assert paddle.left == LEFT_X - 10
    assert paddle.right == LEFT_X + 10
    assert paddle.top == PADDLE_HEIGHT / 2
    assert paddle.bottom == -PADDLE_HEIGHT / 2


def test_paddle_moves_up_and_down():
    paddle = Paddle(LEFT_X)
    paddle.move(PADDLE_STEP)
    assert paddle.y == PADDLE_STEP
    paddle.move(-2 * PADDLE_STEP)
    assert paddle.y == -PADDLE_STEP


def test_paddle_stops_at_the_walls():
    paddle = Paddle(LEFT_X)
    paddle.move(10_000)
    assert paddle.y == TOP - PADDLE_HEIGHT / 2
    paddle.move(-10_000)
    assert paddle.y == -(TOP - PADDLE_HEIGHT / 2)


def test_game_state_moves_the_correct_paddle():
    state = make_state()
    state.move_paddle("left", PADDLE_STEP)
    state.move_paddle("right", -PADDLE_STEP)
    assert state.left.y == PADDLE_STEP
    assert state.right.y == -PADDLE_STEP


def test_game_state_rejects_an_unknown_side():
    with pytest.raises(ValueError):
        make_state().move_paddle("centre", 10)


# --- collisions --------------------------------------------------------
def test_ball_collides_with_the_centre_of_a_paddle():
    assert collides_with_paddle(Ball(LEFT_X, 0), Paddle(LEFT_X))


def test_ball_collides_with_the_edge_of_a_paddle():
    paddle = Paddle(LEFT_X)
    assert collides_with_paddle(Ball(paddle.right + BALL_RADIUS, 0), paddle)


def test_ball_does_not_collide_outside_the_paddle():
    paddle = Paddle(LEFT_X)
    assert not collides_with_paddle(Ball(0, 0), paddle)
    assert not collides_with_paddle(Ball(LEFT_X, TOP), paddle)


def test_bounce_on_the_left_paddle_sends_the_ball_right():
    paddle = Paddle(LEFT_X)
    ball = Ball(LEFT_X, 0, dx=-BALL_SPEED, dy=0)
    bounce_off_paddle(ball, paddle, "left")
    assert ball.dx == BALL_SPEED
    assert ball.x == paddle.right + BALL_RADIUS


def test_bounce_on_the_right_paddle_sends_the_ball_left():
    paddle = Paddle(RIGHT_X)
    ball = Ball(RIGHT_X, 0, dx=BALL_SPEED, dy=0)
    bounce_off_paddle(ball, paddle, "right")
    assert ball.dx == -BALL_SPEED
    assert ball.x == paddle.left - BALL_RADIUS


def test_bounce_adds_spin_from_the_hit_position():
    paddle = Paddle(LEFT_X)
    ball = Ball(LEFT_X, PADDLE_HEIGHT / 2, dx=-BALL_SPEED)
    bounce_off_paddle(ball, paddle, "left")
    assert ball.dy == BALL_SPEED


def test_bounce_always_gives_the_ball_vertical_movement():
    paddle = Paddle(LEFT_X)
    ball = Ball(LEFT_X, 0, dx=-BALL_SPEED, dy=0)
    bounce_off_paddle(ball, paddle, "left")
    assert abs(ball.dy) >= 1


def test_bounce_rejects_an_unknown_side():
    with pytest.raises(ValueError):
        bounce_off_paddle(Ball(), Paddle(LEFT_X), "centre")


# --- walls and points --------------------------------------------------
def test_ball_bounces_off_the_top_wall():
    ball = Ball(0, TOP, dy=BALL_SPEED)
    bounce_off_walls(ball)
    assert ball.y == TOP - BALL_RADIUS
    assert ball.dy == -BALL_SPEED


def test_ball_bounces_off_the_bottom_wall():
    ball = Ball(0, BOTTOM, dy=-BALL_SPEED)
    bounce_off_walls(ball)
    assert ball.y == BOTTOM + BALL_RADIUS
    assert ball.dy == BALL_SPEED


def test_point_scored_on_each_side():
    assert point_scored(Ball(411, 0)) == "left"
    assert point_scored(Ball(-411, 0)) == "right"


def test_no_point_while_the_ball_is_in_play():
    assert point_scored(Ball(0, 0)) is None
    assert point_scored(Ball(390, 0)) is None


# --- game state --------------------------------------------------------
def test_reset_ball_serves_towards_the_requested_side():
    state = make_state()
    state.reset_ball("left")
    assert (state.ball.x, state.ball.y) == (0, 0)
    assert state.ball.dx == -BALL_SPEED
    state.reset_ball("right")
    assert state.ball.dx == BALL_SPEED


def test_reset_ball_rejects_an_unknown_side():
    with pytest.raises(ValueError):
        make_state().reset_ball("up")


def test_update_moves_the_ball():
    state = make_state()
    state.update()
    assert state.ball.x == BALL_SPEED
    assert state.ball.y == BALL_SPEED


def test_update_scores_a_point_and_serves_again():
    state = make_state()
    state.ball.x = 411
    assert state.update() == "point"
    assert state.left_score == 1
    assert state.right_score == 0
    assert (state.ball.x, state.ball.y) == (0, 0)
    assert state.ball.dx == BALL_SPEED


def test_update_counts_the_rally_and_keeps_the_best():
    state = make_state()
    state.ball.x = state.left.right + BALL_RADIUS - 1
    state.ball.dx = -BALL_SPEED
    state.update()
    assert state.rally == 1
    assert state.best_rally == 1
    assert state.ball.dx == BALL_SPEED


def test_update_stops_at_the_winning_score():
    state = make_state()
    state.left_score = WINNING_SCORE - 1
    state.ball.x = 411
    assert state.update() == "win"
    assert state.left_score == WINNING_SCORE
    assert state.winner == "left"
    position = (state.ball.x, state.ball.y)
    assert state.update() is None
    assert (state.ball.x, state.ball.y) == position


def test_reset_match_clears_scores_and_winner():
    state = make_state()
    state.left_score = 3
    state.right_score = 5
    state.winner = "right"
    state.left.y = 30
    state.right.y = -30
    state.reset_match()
    assert state.score_text == "0 - 0"
    assert state.winner is None
    assert state.left.y == 0
    assert state.right.y == 0
    assert state.ball.dx == BALL_SPEED


# --- storage -----------------------------------------------------------
def test_best_rally_is_zero_when_the_file_is_missing(tmp_path):
    assert load_best_rally(tmp_path / "missing.json") == 0


def test_best_rally_round_trip(tmp_path):
    path = tmp_path / "best.json"
    save_best_rally(12, path)
    assert load_best_rally(path) == 12


def test_best_rally_ignores_a_damaged_file(tmp_path):
    path = tmp_path / "best.json"
    path.write_text("{broken", encoding="utf-8")
    assert load_best_rally(path) == 0


@pytest.mark.parametrize("payload", [
    {"best_rally": "many"},
    {"best_rally": -1},
    {"best_rally": True},
    {"other": 3},
    [1, 2, 3],
])
def test_best_rally_rejects_invalid_content(tmp_path, payload):
    path = tmp_path / "best.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert load_best_rally(path) == 0


@pytest.mark.parametrize("value", [-1, "3", 2.5, True])
def test_saving_an_invalid_record_raises(tmp_path, value):
    with pytest.raises(ValueError):
        save_best_rally(value, tmp_path / "best.json")


def test_saving_leaves_no_temporary_files(tmp_path):
    save_best_rally(5, tmp_path / "best.json")
    assert [path.name for path in tmp_path.iterdir()] == ["best.json"]
