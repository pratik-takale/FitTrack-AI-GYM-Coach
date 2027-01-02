
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from app.websockets.connection_manager import (
    ConnectionState,
    WorkoutAlreadyActiveError,
    NoActiveWorkoutError,
)

from app.detectors.registry import UnsupportedExerciseError

from app.services.detection_engine import OutOfOrderFrameError

from app.schemas.websocket import (
    ClientMessage,
    AuthMessage,
    StartWorkoutMessage,
    StartSessionMessage,
    PoseFrameMessage,
    MissingPoseMessage,
    PingMessage,
    StopWorkoutMessage,
    DetectionMessage,
    PongMessage,
    ErrorMessage,
)

from app.websockets.persistent_workout import (
    start_persistent_workout,
    build_persistent_detection,
    validate_persistent_stream,
)

from app.services.workout_service import (
    WorkoutNotFoundError,
    ExerciseUnavailableError,
    InvalidWorkoutStateError,
    StaleWorkoutStreamError,
)


async def handle_message(
    connection: ConnectionState,
    message: ClientMessage,
) -> BaseModel:

    try:

        # Validate persistent workout stream
        if (
            connection.has_persistent_workout
            and isinstance(
                message,
                (
                    PoseFrameMessage,
                    MissingPoseMessage,
                    PingMessage,
                ),
            )
        ):

            await run_in_threadpool(
                validate_persistent_stream,
                connection,
            )

        # AUTHENTICATION
        if isinstance(message, AuthMessage):

            return ErrorMessage(
                code="ALREADY_AUTHENTICATED",
                message="Connection is already authenticated",
            )

        # START PERSISTENT WORKOUT
        if isinstance(message, StartSessionMessage):

            return await run_in_threadpool(
                start_persistent_workout,
                connection,
                message,
            )

        # START TEMPORARY WORKOUT
        if isinstance(message, StartWorkoutMessage):

            return connection.start_workout(
                exercise_slug=message.exercise_slug,
                smoothing_mode=message.smoothing_mode,
            )

        # PROCESS POSE FRAME
        if isinstance(message, PoseFrameMessage):

            engine = connection.require_engine()

            result = await run_in_threadpool(
                engine.process,
                message.frame,
            )

            if connection.has_persistent_workout:

                return await run_in_threadpool(
                    build_persistent_detection,
                    connection,
                    result,
                    message.frame.timestamp_ms,
                )

            return DetectionMessage(
                timestamp_ms=message.frame.timestamp_ms,
                result=result,
            )

        # PROCESS MISSING POSE
        if isinstance(message, MissingPoseMessage):

            engine = connection.require_engine()

            result = await run_in_threadpool(
                engine.process_missing_pose,
                message.timestamp_ms,
            )

            if connection.has_persistent_workout:

                return await run_in_threadpool(
                    build_persistent_detection,
                    connection,
                    result,
                    message.timestamp_ms,
                )

            return DetectionMessage(
                timestamp_ms=message.timestamp_ms,
                result=result,
            )

        # PING / PONG
        if isinstance(message, PingMessage):

            return PongMessage()

        # STOP WORKOUT
        if isinstance(message, StopWorkoutMessage):

            return connection.stop_workout()

        # UNKNOWN MESSAGE
        return ErrorMessage(
            code="UNKNOWN_MESSAGE",
            message="Unsupported message type",
        )

    # WORKOUT EXCEPTIONS
    except WorkoutNotFoundError:

        connection.clear()

        return ErrorMessage(
            code="WORKOUT_NOT_FOUND",
            message="Workout session not found",
        )

    except ExerciseUnavailableError:

        connection.clear()

        return ErrorMessage(
            code="EXERCISE_UNAVAILABLE",
            message="Exercise is unavailable",
        )

    except InvalidWorkoutStateError as exc:

        connection.clear()

        return ErrorMessage(
            code="INVALID_WORKOUT_STATE",
            message=str(exc),
        )

    except StaleWorkoutStreamError:

        connection.clear()

        return ErrorMessage(
            code="STALE_WORKOUT_STREAM",
            message="This workout is active in another connection",
        )

    # EXISTING WEBSOCKET EXCEPTIONS
    except WorkoutAlreadyActiveError:

        return ErrorMessage(
            code="WORKOUT_ALREADY_ACTIVE",
            message="Stop the current workout first",
        )

    except NoActiveWorkoutError:

        return ErrorMessage(
            code="NO_ACTIVE_WORKOUT",
            message="Start a workout first",
        )

    except UnsupportedExerciseError:

        return ErrorMessage(
            code="UNSUPPORTED_EXERCISE",
            message="Exercise is not supported",
        )

    except OutOfOrderFrameError:

        return ErrorMessage(
            code="OUTDATED_FRAME",
            message="Duplicate or outdated pose frame",
        )
