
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
    PoseFrameMessage,
    MissingPoseMessage,
    PingMessage,
    StopWorkoutMessage,
    DetectionMessage,
    PongMessage,
    ErrorMessage,
)


async def handle_message(
    connection: ConnectionState,
    message: ClientMessage,
) -> BaseModel:

    try:

        if isinstance(message, AuthMessage):

            return ErrorMessage(
                code="ALREADY_AUTHENTICATED",
                message="Connection is already authenticated",
            )

        if isinstance(message, StartWorkoutMessage):

            return connection.start_workout(
                exercise_slug=message.exercise_slug,
                smoothing_mode=message.smoothing_mode,
            )

        if isinstance(message, PoseFrameMessage):

            engine = connection.require_engine()

            result = await run_in_threadpool(
                engine.process,
                message.frame,
            )

            return DetectionMessage(
                timestamp_ms=message.frame.timestamp_ms,
                result=result,
            )

        if isinstance(message, MissingPoseMessage):

            engine = connection.require_engine()

            result = await run_in_threadpool(
                engine.process_missing_pose,
                message.timestamp_ms,
            )

            return DetectionMessage(
                timestamp_ms=message.timestamp_ms,
                result=result,
            )

        if isinstance(message, PingMessage):

            return PongMessage()

        if isinstance(message, StopWorkoutMessage):

            return connection.stop_workout()

        return ErrorMessage(
            code="UNKNOWN_MESSAGE",
            message="Unsupported message type",
        )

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
