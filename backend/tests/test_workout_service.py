from uuid import uuid4

import pytest

from sqlalchemy.orm import Session

from app.db.session import engine
from app.models.user import User
from app.models.exercise import Exercise

from app.schemas.workout import WorkoutCreate

from app.repositories import workout_repository
from app.services.workout_service import (
    StaleWorkoutStreamError,
)
from app.services.workout_service import (
    create_workout,
    get_workout,
    start_set,
    record_reps,
    cancel_workout,
    get_progress,
    WorkoutNotFoundError,
    ExerciseUnavailableError,
    InvalidWorkoutStateError,
)

@pytest.fixture
def workout_db():

    connection = engine.connect()
    transaction = connection.begin()

    db = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        expire_on_commit=False,
    )

    try:
        yield db

    finally:
        db.close()
        transaction.rollback()
        connection.close()

@pytest.fixture
def workout_user(workout_db):

    unique_id = uuid4().hex[:12]

    user = User(
        username=f"test_{unique_id}",
        email=f"test_{unique_id}@example.com",
        password_hash="test-only-password-hash",
        is_active=True,
    )

    workout_db.add(user)
    workout_db.flush()

    return user

@pytest.fixture
def workout(workout_db, workout_user):

    payload = WorkoutCreate(
        exercise_slug="squat",
        target_sets=2,
        reps_per_set=3,
    )

    return create_workout(
        workout_db,
        workout_user.id,
        payload,
    )

def test_create_workout(workout):

    assert workout.status == "active"

    assert len(workout.workout_sets) == 2

    assert workout.workout_sets[0].target_reps == 3

    assert workout.workout_sets[0].status == "pending"

    assert workout.workout_sets[1].set_number == 2

def test_unavailable_exercise(
    workout_db,
    workout_user,
):

    payload = WorkoutCreate(
        exercise_slug="unknown_exercise",
        target_sets=2,
        reps_per_set=3,
    )

    with pytest.raises(ExerciseUnavailableError):

        create_workout(
            workout_db,
            workout_user.id,
            payload,
        )

def test_workout_ownership(
    workout_db,
    workout,
):

    with pytest.raises(WorkoutNotFoundError):

        get_workout(
            workout_db,
            workout.id,
            -1,
        )

def test_start_set(workout_db, workout):

    result = start_set(
        workout_db,
        workout.id,
        workout.user_id,
        workout.workout_sets[0].id,
    )

    assert result.workout_sets[0].status == "active"

    assert result.workout_sets[0].started_at is not None

def test_cannot_skip_set(workout_db, workout):

    with pytest.raises(InvalidWorkoutStateError):

        start_set(
            workout_db,
            workout.id,
            workout.user_id,
            workout.workout_sets[1].id,
        )

def test_duplicate_reps(workout_db, workout):

    set_id = workout.workout_sets[0].id

    start_set(
        workout_db,
        workout.id,
        workout.user_id,
        set_id,
    )

    for reps in [1, 2, 2, 1]:

        record_reps(
            workout_db,
            workout.id,
            workout.user_id,
            set_id,
            reps,
        )

    assert workout.workout_sets[0].completed_reps == 2

def test_complete_workout(workout_db, workout):

    for workout_set in workout.workout_sets:

        start_set(
            workout_db,
            workout.id,
            workout.user_id,
            workout_set.id,
        )

        record_reps(
            workout_db,
            workout.id,
            workout.user_id,
            workout_set.id,
            3,
        )

    assert workout.status == "completed"

    assert workout.completed_at is not None

    assert all(
        item.status == "completed"
        for item in workout.workout_sets
    )

def test_cancel_workout(workout_db, workout):

    result = cancel_workout(
        workout_db,
        workout.id,
        workout.user_id,
    )

    assert result.status == "cancelled"

    assert all(
        item.status == "cancelled"
        for item in result.workout_sets
    )

def test_workout_progress(workout_db, workout):

    set_id = workout.workout_sets[0].id

    start_set(
        workout_db,
        workout.id,
        workout.user_id,
        set_id,
    )

    record_reps(
        workout_db,
        workout.id,
        workout.user_id,
        set_id,
        3,
    )

    progress = get_progress(
        workout_db,
        workout.id,
        workout.user_id,
    )

    assert progress.total_reps == 3

    assert progress.sets_completed == 1

    assert progress.current_set_number == 2

    assert progress.progress_percent == 50.0
def test_workout_stream_takeover(
    workout_db,
    workout,
):

    set_id = workout.workout_sets[0].id

    old_stream = str(uuid4())
    new_stream = str(uuid4())

    start_set(
        workout_db,
        workout.id,
        workout.user_id,
        set_id,
        stream_token=old_stream,
    )

    record_reps(
        workout_db,
        workout.id,
        workout.user_id,
        set_id,
        1,
        stream_token=old_stream,
    )

    start_set(
        workout_db,
        workout.id,
        workout.user_id,
        set_id,
        stream_token=new_stream,
    )

    assert workout.stream_token == new_stream

    assert workout.workout_sets[0].completed_reps == 1

    with pytest.raises(StaleWorkoutStreamError):

        record_reps(
            workout_db,
            workout.id,
            workout.user_id,
            set_id,
            2,
            stream_token=old_stream,
        )

    record_reps(
        workout_db,
        workout.id,
        workout.user_id,
        set_id,
        2,
        stream_token=new_stream,
    )

    assert workout.workout_sets[0].completed_reps == 2


def test_unassigned_stream_rejected(
    workout_db,
    workout,
):

    set_id = workout.workout_sets[0].id

    start_set(
        workout_db,
        workout.id,
        workout.user_id,
        set_id,
        stream_token=str(uuid4()),
    )

    with pytest.raises(StaleWorkoutStreamError):

        record_reps(
            workout_db,
            workout.id,
            workout.user_id,
            set_id,
            1,
        )


def test_stream_duplicate_reps(
    workout_db,
    workout,
):

    set_id = workout.workout_sets[0].id

    token = str(uuid4())

    start_set(
        workout_db,
        workout.id,
        workout.user_id,
        set_id,
        stream_token=token,
    )

    for reps in [1, 2, 2, 1]:

        record_reps(
            workout_db,
            workout.id,
            workout.user_id,
            set_id,
            reps,
            stream_token=token,
        )

    assert workout.workout_sets[0].completed_reps == 2