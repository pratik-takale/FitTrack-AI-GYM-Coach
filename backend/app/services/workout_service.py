
from contextlib import contextmanager
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.exercise import Exercise
from app.models.workout_session import WorkoutSession
from app.schemas.detection import FormIssueEvent
from app.repositories import form_event_repository
from app.repositories import workout_repository as repository

from app.detectors.registry import is_exercise_supported

from app.schemas.workout import (
    WorkoutCreate,
    WorkoutSessionStatus,
    WorkoutSetStatus,
    WorkoutProgressResponse,
    WorkoutHistoryResponse,
    WorkoutSessionResponse,
)


# ============================================================
# CUSTOM EXCEPTIONS
# ============================================================

class WorkoutNotFoundError(Exception):
    pass


class ExerciseUnavailableError(Exception):
    pass


class InvalidWorkoutStateError(Exception):
    pass


class StaleWorkoutStreamError(Exception):
    pass


# ============================================================
# DATABASE TRANSACTION
# ============================================================

@contextmanager
def _transaction(db: Session):

    try:
        yield
        db.commit()

    except Exception:
        db.rollback()
        raise


# ============================================================
# WORKOUT SESSION HELPERS
# ============================================================

def _get_owned_session(
    db: Session,
    session_id: int,
    user_id: int,
    for_update: bool = False,
) -> WorkoutSession:

    session = repository.get_owned_session(
        db=db,
        session_id=session_id,
        user_id=user_id,
        for_update=for_update,
    )

    if session is None:
        raise WorkoutNotFoundError(
            "Workout session not found"
        )

    return session


def _require_active(session: WorkoutSession):

    if session.status != WorkoutSessionStatus.ACTIVE.value:

        raise InvalidWorkoutStateError(
            "Workout session is not active"
        )


def _current_set(session: WorkoutSession):

    return next(
        (
            workout_set
            for workout_set in session.workout_sets
            if workout_set.status in (
                WorkoutSetStatus.PENDING.value,
                WorkoutSetStatus.ACTIVE.value,
            )
        ),
        None,
    )


def _update_duration(workout_set, now: datetime):

    if workout_set.started_at is not None:

        workout_set.duration_seconds = max(
            workout_set.duration_seconds,
            (
                now - workout_set.started_at
            ).total_seconds(),
        )


def _validate_stream_token(
    session: WorkoutSession,
    stream_token: str | None,
):

    if session.stream_token != stream_token:

        raise StaleWorkoutStreamError(
            "Workout stream is no longer authorized"
        )


# ============================================================
# CREATE WORKOUT
# ============================================================

def create_workout(
    db: Session,
    user_id: int,
    payload: WorkoutCreate,
) -> WorkoutSession:

    with _transaction(db):

        exercise = repository.get_active_exercise(
            db,
            payload.exercise_slug,
        )

        if (
            exercise is None
            or not is_exercise_supported(
                payload.exercise_slug
            )
        ):

            raise ExerciseUnavailableError(
                "Exercise is unavailable"
            )

        return repository.create_session(
            db=db,
            user_id=user_id,
            exercise_id=exercise.id,
            target_sets=payload.target_sets,
            reps_per_set=payload.reps_per_set,
        )


# ============================================================
# GET WORKOUT
# ============================================================

def get_workout(
    db: Session,
    session_id: int,
    user_id: int,
) -> WorkoutSession:

    return _get_owned_session(
        db=db,
        session_id=session_id,
        user_id=user_id,
    )


# ============================================================
# START WORKOUT SET
# ============================================================

def start_set(
    db: Session,
    session_id: int,
    user_id: int,
    set_id: int,
    stream_token: str | None = None,
) -> WorkoutSession:

    with _transaction(db):

        session = _get_owned_session(
            db,
            session_id,
            user_id,
            for_update=True,
        )

        _require_active(session)

        workout_set = _current_set(session)

        if workout_set is None or workout_set.id != set_id:
            raise InvalidWorkoutStateError(
                "Only the current set can be started"
            )

        # Stream takeover / authorization
        if stream_token is not None:
            session.stream_token = stream_token

        elif session.stream_token is not None:
            raise StaleWorkoutStreamError(
                "Workout stream is already assigned"
            )

        workout_set.status = WorkoutSetStatus.ACTIVE.value

        if workout_set.started_at is None:
            workout_set.started_at = datetime.now(
                timezone.utc
            )

        return session

# RECORD REPS
# ============================================================
def record_reps(
    db: Session,
    session_id: int,
    user_id: int,
    set_id: int,
    completed_reps: int,
    stream_token: str | None = None,
    form_events: list[FormIssueEvent] | None = None,
    form_metrics: dict | None = None,
) -> WorkoutSession:

    if type(completed_reps) is not int or completed_reps < 0:

        raise ValueError(
            "Completed reps must be a non-negative integer"
        )

    with _transaction(db):

        session = _get_owned_session(
            db,
            session_id,
            user_id,
            for_update=True,
        )

        if session.stream_token != stream_token:

            raise StaleWorkoutStreamError(
                "Workout stream is no longer authorized"
            )

        workout_set = next(
            (
                item
                for item in session.workout_sets
                if item.id == set_id
            ),
            None,
        )

        if workout_set is None:

            raise InvalidWorkoutStateError(
                "Invalid workout set"
            )

        if completed_reps > workout_set.target_reps:

            raise InvalidWorkoutStateError(
                "Repetition count exceeds set target"
            )

        if (
            workout_set.status
            == WorkoutSetStatus.COMPLETED.value
        ):

            return session

        _require_active(session)

        current_set = _current_set(session)

        if (
            current_set is None
            or current_set.id != set_id
            or workout_set.status
            != WorkoutSetStatus.ACTIVE.value
        ):

            raise InvalidWorkoutStateError(
                "Workout set is not active"
            )

        # Save confirmed form events.
        if form_events:

            if stream_token is None:

                raise StaleWorkoutStreamError(
                    "Form events require an authorized stream"
                )

            form_event_repository.save_form_events(
                db=db,
                set_id=workout_set.id,
                stream_token=stream_token,
                events=form_events,
                metrics=form_metrics,
            )

        # Ignore duplicate or older repetition updates.
        if completed_reps <= workout_set.completed_reps:

            return session

        now = datetime.now(timezone.utc)

        workout_set.completed_reps = completed_reps

        _update_duration(workout_set, now)

        if (
            workout_set.completed_reps
            == workout_set.target_reps
        ):

            workout_set.status = (
                WorkoutSetStatus.COMPLETED.value
            )

            workout_set.completed_at = now

        if all(
            item.status == WorkoutSetStatus.COMPLETED.value
            for item in session.workout_sets
        ):

            session.status = (
                WorkoutSessionStatus.COMPLETED.value
            )

            session.completed_at = now

        return session
# ============================================================
# CANCEL WORKOUT
# ============================================================

def cancel_workout(
    db: Session,
    session_id: int,
    user_id: int,
) -> WorkoutSession:

    with _transaction(db):

        session = _get_owned_session(
            db,
            session_id,
            user_id,
            for_update=True,
        )

        if (
            session.status
            == WorkoutSessionStatus.CANCELLED.value
        ):

            return session

        _require_active(session)

        now = datetime.now(timezone.utc)

        session.status = (
            WorkoutSessionStatus.CANCELLED.value
        )

        session.completed_at = now

        for workout_set in session.workout_sets:

            if workout_set.status in (
                WorkoutSetStatus.PENDING.value,
                WorkoutSetStatus.ACTIVE.value,
            ):

                _update_duration(
                    workout_set,
                    now,
                )

                workout_set.status = (
                    WorkoutSetStatus.CANCELLED.value
                )

                workout_set.completed_at = now

        return session


# ============================================================
# GET WORKOUT PROGRESS
# ============================================================
def get_progress(
    db: Session,
    session_id: int,
    user_id: int,
) -> WorkoutProgressResponse:

    session = _get_owned_session(
        db,
        session_id,
        user_id,
    )

    return build_progress(db, session)


def build_progress(
    db: Session,
    session: WorkoutSession,
) -> WorkoutProgressResponse:

    workout_sets = session.workout_sets

    if not workout_sets:

        raise InvalidWorkoutStateError(
            "Workout contains no planned sets"
        )

    first_set = workout_sets[0]

    if any(
        item.exercise_id != first_set.exercise_id
        or item.target_reps != first_set.target_reps
        for item in workout_sets
    ):

        raise InvalidWorkoutStateError(
            "Unsupported workout plan"
        )

    exercise = db.get(
        Exercise,
        first_set.exercise_id,
    )

    if exercise is None:

        raise ExerciseUnavailableError(
            "Exercise not found"
        )

    target_sets = len(workout_sets)

    sets_completed = sum(
        item.status == WorkoutSetStatus.COMPLETED.value
        for item in workout_sets
    )

    total_reps = sum(
        item.completed_reps
        for item in workout_sets
    )

    target_total_reps = sum(
        item.target_reps
        for item in workout_sets
    )

    current_set = (
        _current_set(session)
        if session.status
        == WorkoutSessionStatus.ACTIVE.value
        else None
    )

    progress_percent = min(
        100.0,
        round(
            total_reps / target_total_reps * 100,
            2,
        ),
    )

    return WorkoutProgressResponse(
        session_id=session.id,
        exercise_slug=exercise.slug,
        status=session.status,
        target_sets=target_sets,
        sets_completed=sets_completed,
        current_set_number=(
            current_set.set_number
            if current_set else None
        ),
        current_set_reps=(
            current_set.completed_reps
            if current_set else 0
        ),
        reps_per_set=first_set.target_reps,
        total_reps=total_reps,
        progress_percent=progress_percent,
    )

# ============================================================
# GET WORKOUT HISTORY
# ============================================================

def get_history(
    db: Session,
    user_id: int,
    page: int = 1,
    page_size: int = 20,
) -> WorkoutHistoryResponse:

    sessions = repository.get_workout_history(
        db=db,
        user_id=user_id,
        page=page,
        page_size=page_size,
    )

    total = repository.count_workout_sessions(
        db=db,
        user_id=user_id,
    )

    return WorkoutHistoryResponse(
        items=[
            WorkoutSessionResponse.model_validate(
                session
            )
            for session in sessions
        ],
        total=total,
        page=page,
        page_size=page_size,
    )
