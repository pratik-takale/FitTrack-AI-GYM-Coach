from uuid import uuid4

import pytest

from app.schemas.workout import WorkoutProgressResponse
from app.websockets.workout_state import PersistentWorkoutState


@pytest.fixture
def workout_state():

    progress = WorkoutProgressResponse(
        session_id=1,
        exercise_slug="squat",
        status="active",
        target_sets=3,
        sets_completed=0,
        current_set_number=1,
        current_set_reps=6,
        reps_per_set=10,
        total_reps=6,
        progress_percent=20.0,
    )

    return PersistentWorkoutState(
        session_id=1,
        set_id=2,
        stream_token=str(uuid4()),
        initial_reps=6,
        target_reps=10,
        progress=progress,
    )


def test_resume_saved_reps(workout_state):

    assert workout_state.calculate_completed_reps(0) == 6


def test_add_detected_reps(workout_state):

    assert workout_state.calculate_completed_reps(3) == 9


def test_limit_reps_to_target(workout_state):

    assert workout_state.calculate_completed_reps(20) == 10


def test_set_not_completed(workout_state):

    assert workout_state.is_set_completed(3) is False


def test_set_completed(workout_state):

    assert workout_state.is_set_completed(4) is True