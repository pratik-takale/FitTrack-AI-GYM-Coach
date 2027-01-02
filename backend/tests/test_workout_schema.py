import pytest

from pydantic import ValidationError

from app.schemas.workout import (
    WorkoutCreate,
    WorkoutSessionStatus,
    WorkoutSetStatus,
)


def test_valid_workout():

    workout = WorkoutCreate(
        exercise_slug="squat",
        target_sets=3,
        reps_per_set=10,
    )

    assert workout.exercise_slug == "squat"
    assert workout.target_sets == 3
    assert workout.reps_per_set == 10


@pytest.mark.parametrize(
    "target_sets",
    [0, -1, 21],
)
def test_invalid_target_sets(target_sets):

    with pytest.raises(ValidationError):

        WorkoutCreate(
            exercise_slug="squat",
            target_sets=target_sets,
            reps_per_set=10,
        )


@pytest.mark.parametrize(
    "reps_per_set",
    [0, -1, 101],
)
def test_invalid_reps_per_set(reps_per_set):

    with pytest.raises(ValidationError):

        WorkoutCreate(
            exercise_slug="squat",
            target_sets=3,
            reps_per_set=reps_per_set,
        )


@pytest.mark.parametrize(
    "exercise_slug",
    ["", "Squat", "invalid slug"],
)
def test_invalid_exercise_slug(exercise_slug):

    with pytest.raises(ValidationError):

        WorkoutCreate(
            exercise_slug=exercise_slug,
            target_sets=3,
            reps_per_set=10,
        )


def test_extra_fields_rejected():

    with pytest.raises(ValidationError):

        WorkoutCreate(
            exercise_slug="squat",
            target_sets=3,
            reps_per_set=10,
            completed_reps=100,
        )


def test_string_reps_rejected():

    with pytest.raises(ValidationError):

        WorkoutCreate(
            exercise_slug="squat",
            target_sets=3,
            reps_per_set="10",
        )


def test_workout_session_status():

    assert WorkoutSessionStatus.ACTIVE.value == "active"

    assert WorkoutSessionStatus.COMPLETED.value == (
        "completed"
    )

    assert WorkoutSessionStatus.CANCELLED.value == (
        "cancelled"
    )


def test_workout_set_status():

    assert WorkoutSetStatus.PENDING.value == "pending"

    assert WorkoutSetStatus.ACTIVE.value == "active"

    assert WorkoutSetStatus.COMPLETED.value == "completed"

    assert WorkoutSetStatus.CANCELLED.value == "cancelled"