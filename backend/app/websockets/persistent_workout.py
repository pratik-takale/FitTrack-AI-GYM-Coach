from uuid import uuid4
from time import monotonic

from app.core.config import settings
from app.db.session import SessionLocal

from app.services import workout_service
from app.services.detection_engine import DetectionEngine

from app.repositories import workout_repository
from app.services.workout_cache import (
    cache_workout_progress,
)
from app.schemas.detection import DetectionResult

from app.schemas.websocket import (
    StartSessionMessage,
    WorkoutSetStartedMessage,
    WorkoutSessionDetectionMessage,
)

from app.websockets.connection_manager import (
    ConnectionState,
    WorkoutAlreadyActiveError,
)

from app.websockets.workout_state import (
    PersistentWorkoutState,
)


def start_persistent_workout(
    connection: ConnectionState,
    message: StartSessionMessage,
) -> WorkoutSetStartedMessage:

    if connection.has_active_workout:

        raise WorkoutAlreadyActiveError(
            "A workout is already active"
        )

    stream_token = str(uuid4())

    with SessionLocal() as db:

        session = workout_repository.get_owned_session(
            db=db,
            session_id=message.session_id,
            user_id=connection.user_id,
            for_update=True,
        )

        if session is None:

            raise workout_service.WorkoutNotFoundError(
                "Workout session not found"
            )

        if session.status != "active":

            raise workout_service.InvalidWorkoutStateError(
                "Workout is not active"
            )

        workout_set = next(
            (
                item
                for item in session.workout_sets
                if item.id == message.set_id
            ),
            None,
        )

        if workout_set is None:

            raise workout_service.InvalidWorkoutStateError(
                "Workout set not found"
            )

        progress = workout_service.build_progress(
            db,
            session,
        )

        if (
            progress.current_set_number
            != workout_set.set_number
        ):

            raise workout_service.InvalidWorkoutStateError(
                "Only the current set can be started"
            )

        exercise_slug = progress.exercise_slug

        engine = DetectionEngine(
            exercise_slug=exercise_slug,
            smoothing_enabled=(
                message.smoothing_mode == "landmark"
            ),
            angle_smoothing_enabled=(
                message.smoothing_mode == "angle"
            ),
        )

        initial_reps = workout_set.completed_reps

        target_reps = workout_set.target_reps

        workout_service.start_set(
            db=db,
            session_id=message.session_id,
            user_id=connection.user_id,
            set_id=message.set_id,
            stream_token=stream_token,
        )

    connection.engine = engine

    connection.persistent_workout = (
        PersistentWorkoutState(
            session_id=message.session_id,
            set_id=message.set_id,
            stream_token=stream_token,
            initial_reps=initial_reps,
            target_reps=target_reps,
            progress=progress,
        )
    )
    cache_workout_progress(
    user_id=connection.user_id,
    stream_token=stream_token,
    progress=progress,
)
    return WorkoutSetStartedMessage(
        session_id=message.session_id,
        set_id=message.set_id,
        smoothing_mode=message.smoothing_mode,
        progress=progress,
    )


def build_persistent_detection(
    connection: ConnectionState,
    result: DetectionResult,
    timestamp_ms: int,
) -> WorkoutSessionDetectionMessage:

    state = connection.persistent_workout

    if state is None:

        raise workout_service.InvalidWorkoutStateError(
            "Persistent workout is not active"
        )

    completed_reps = state.calculate_completed_reps(
        result.reps
    )

    set_completed = False

    workout_completed = False

    # Write to PostgreSQL only when repetition
    # progress has increased.
    if completed_reps > state.progress.current_set_reps:

        with SessionLocal() as db:

            session = workout_service.record_reps(
                db=db,
                session_id=state.session_id,
                user_id=connection.user_id,
                set_id=state.set_id,
                completed_reps=completed_reps,
                stream_token=state.stream_token,
            )

            workout_set = next(
                item
                for item in session.workout_sets
                if item.id == state.set_id
            )

            state.progress = workout_service.build_progress(
                db,
                session,
            )

            set_completed = (
                workout_set.status == "completed"
            )

            workout_completed = (
                session.status == "completed"
            )

    response = WorkoutSessionDetectionMessage(
        session_id=state.session_id,
        set_id=state.set_id,
        timestamp_ms=timestamp_ms,
        result=result,
        progress=state.progress,
        set_completed=set_completed,
        workout_completed=workout_completed,
    )

    if set_completed or workout_completed:

        connection.clear()
    cache_workout_progress(
      user_id=connection.user_id,
      stream_token=state.stream_token,
      progress=state.progress,
)
    return response
def validate_persistent_stream(
    connection: ConnectionState,
    force: bool = False,
) -> None:

    state = connection.persistent_workout

    if state is None:
        return

    elapsed = (
        monotonic() - state.last_validated_at
    )

    if (
        not force
        and elapsed < settings.WS_WORKOUT_RECHECK_SECONDS
    ):

        return

    with SessionLocal() as db:

        session = workout_repository.get_owned_session(
            db=db,
            session_id=state.session_id,
            user_id=connection.user_id,
        )

        if session is None:

            raise workout_service.WorkoutNotFoundError(
                "Workout session not found"
            )

        if session.stream_token != state.stream_token:

            raise workout_service.StaleWorkoutStreamError(
                "Workout stream is no longer authorized"
            )

        if session.status != "active":

            raise workout_service.InvalidWorkoutStateError(
                "Workout session is not active"
            )

        workout_set = next(
            (
                item
                for item in session.workout_sets
                if item.id == state.set_id
            ),
            None,
        )

        if (
            workout_set is None
            or workout_set.status != "active"
        ):

            raise workout_service.InvalidWorkoutStateError(
                "Workout set is not active"
            )

    state.last_validated_at = monotonic()