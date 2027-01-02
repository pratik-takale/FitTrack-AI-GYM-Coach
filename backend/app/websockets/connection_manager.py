
from dataclasses import dataclass, field
from uuid import UUID, uuid4

from fastapi import WebSocket

from app.core.config import settings
from app.websockets.auth import WebSocketAuthContext
from app.services.detection_engine import DetectionEngine


from app.websockets.workout_state import PersistentWorkoutState

from app.schemas.websocket import (
    WorkoutStartedMessage,
    WorkoutStoppedMessage,
    WorkoutSessionStoppedMessage,
)

class WorkoutAlreadyActiveError(Exception):
    pass


class NoActiveWorkoutError(Exception):
    pass


class ConnectionLimitError(Exception):
    pass


@dataclass
class ConnectionState:

    websocket: WebSocket

    auth: WebSocketAuthContext

    connection_id: UUID = field(
        default_factory=uuid4
    )

    engine: DetectionEngine | None = None
    persistent_workout: PersistentWorkoutState | None = None
    @property
    def user_id(self) -> int:

        return self.auth.user_id

    @property
    def has_active_workout(self) -> bool:

        return self.engine is not None
    @property
    def has_persistent_workout(self) -> bool:

        return self.persistent_workout is not None
    def start_workout(
        self,
        exercise_slug: str,
        smoothing_mode: str = "landmark",
    ) -> WorkoutStartedMessage:

        if self.engine is not None:

            raise WorkoutAlreadyActiveError(
                "A workout is already active"
            )

        if smoothing_mode not in (
            "raw",
            "landmark",
            "angle",
        ):

            raise ValueError(
                "Invalid smoothing mode"
            )

        engine = DetectionEngine(
            exercise_slug=exercise_slug,

            smoothing_enabled=(
                smoothing_mode == "landmark"
            ),

            angle_smoothing_enabled=(
                smoothing_mode == "angle"
            ),
        )

        self.engine = engine

        return WorkoutStartedMessage(
            exercise_slug=exercise_slug,

            smoothing_mode=smoothing_mode,

            reps=engine.reps,
        )

    def require_engine(self) -> DetectionEngine:

        if self.engine is None:

            raise NoActiveWorkoutError(
                "Start a workout before sending pose data"
            )

        return self.engine
    def stop_workout(
        self,
    ) -> WorkoutStoppedMessage | WorkoutSessionStoppedMessage:

        engine = self.require_engine()

        if self.persistent_workout is not None:

            response = WorkoutSessionStoppedMessage(
                session_id=self.persistent_workout.session_id,
                set_id=self.persistent_workout.set_id,
        )

        else:

            response = WorkoutStoppedMessage(
                exercise_slug=engine.exercise,
                reps=engine.reps,
        )

        self.clear()

        return response
    
    def clear(self) -> None:

        self.engine = None

        self.persistent_workout = None

class ConnectionManager:

    def __init__(
        self,
        max_connections: int = settings.WS_MAX_CONNECTIONS,
        max_per_user: int = settings.WS_MAX_CONNECTIONS_PER_USER,
        max_pending_auth: int = settings.WS_MAX_PENDING_AUTH,
    ):

        if min(
            max_connections,
            max_per_user,
            max_pending_auth,
        ) <= 0:

            raise ValueError(
                "Invalid connection limits"
            )

        self.max_connections = max_connections

        self.max_per_user = max_per_user

        self.max_pending_auth = max_pending_auth

        self._pending_auth = 0

        self._connections: dict[
            UUID, ConnectionState
        ] = {}

    @property
    def pending_auth_count(self) -> int:

        return self._pending_auth

    def reserve_auth_slot(self) -> bool:

        if self._pending_auth >= self.max_pending_auth:

            return False

        if (
            self.active_count + self._pending_auth
            >= self.max_connections
        ):

            return False

        self._pending_auth += 1

        return True

    def release_auth_slot(self) -> None:

        if self._pending_auth > 0:

            self._pending_auth -= 1

    def register(
        self,
        websocket: WebSocket,
        auth: WebSocketAuthContext,
    ) -> ConnectionState:

        if self.active_count >= self.max_connections:

            raise ConnectionLimitError(
                "Maximum connections reached"
            )

        if (
            self.count_by_user(auth.user_id)
            >= self.max_per_user
        ):

            raise ConnectionLimitError(
                "Maximum user connections reached"
            )

        connection = ConnectionState(
            websocket=websocket,

            auth=auth,
        )

        self._connections[
            connection.connection_id
        ] = connection

        return connection

    def unregister(
        self,
        connection_id: UUID,
    ) -> None:

        connection = self._connections.pop(
            connection_id,
            None,
        )

        if connection is not None:

            connection.clear()

    def get(
        self,
        connection_id: UUID,
    ) -> ConnectionState | None:

        return self._connections.get(
            connection_id
        )

    @property
    def active_count(self) -> int:

        return len(self._connections)

    def count_by_user(
        self,
        user_id: int,
    ) -> int:

        return sum(

            connection.user_id == user_id

            for connection in self._connections.values()

        )


connection_manager = ConnectionManager()
