
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    TypeAdapter,
)

from app.schemas.workout import WorkoutProgressResponse
from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult
from app.schemas.coach import CoachFeedbackResponse


# -----------------------
# Client message base
# -----------------------

class ClientMessageBase(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )


# -----------------------
# Client messages
# -----------------------

class AuthMessage(ClientMessageBase):

    type: Literal["auth"]

    access_token: SecretStr = Field(
        min_length=1,
        max_length=4096,
    )


class StartWorkoutMessage(ClientMessageBase):

    type: Literal["start"]

    exercise_slug: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^[a-z0-9_]+$",
    )

    smoothing_mode: Literal[
        "raw",
        "landmark",
        "angle",
    ] = "landmark"


class StartSessionMessage(ClientMessageBase):

    type: Literal["start_session"] = "start_session"

    session_id: int = Field(
        gt=0,
        strict=True,
    )

    set_id: int = Field(
        gt=0,
        strict=True,
    )

    smoothing_mode: Literal[
        "raw",
        "landmark",
        "angle",
    ] = "landmark"


class CoachPollMessage(ClientMessageBase):

    type: Literal["coach_poll"]


class PoseFrameMessage(ClientMessageBase):

    type: Literal["pose"]

    frame: PoseFrame


class MissingPoseMessage(ClientMessageBase):

    type: Literal["no_pose"]

    timestamp_ms: int = Field(ge=0)


class PingMessage(ClientMessageBase):

    type: Literal["ping"]


class StopWorkoutMessage(ClientMessageBase):

    type: Literal["stop"]


# -----------------------
# Client message union
# -----------------------

ClientMessage = Annotated[
    AuthMessage
    | StartWorkoutMessage
    | StartSessionMessage
    | CoachPollMessage
    | PoseFrameMessage
    | MissingPoseMessage
    | PingMessage
    | StopWorkoutMessage,
    Field(discriminator="type"),
]

client_message_adapter = TypeAdapter(ClientMessage)


# -----------------------
# Server messages
# -----------------------

class AuthenticatedMessage(BaseModel):

    type: Literal["authenticated"] = "authenticated"

    user_id: int


class WorkoutStartedMessage(BaseModel):

    type: Literal[
        "workout_started"
    ] = "workout_started"

    exercise_slug: str

    smoothing_mode: str

    reps: int = 0


class DetectionMessage(BaseModel):

    type: Literal["detection"] = "detection"

    timestamp_ms: int

    result: DetectionResult


class WorkoutStoppedMessage(BaseModel):

    type: Literal[
        "workout_stopped"
    ] = "workout_stopped"

    exercise_slug: str

    reps: int


class PongMessage(BaseModel):

    type: Literal["pong"] = "pong"


class ErrorMessage(BaseModel):

    type: Literal["error"] = "error"

    code: str

    message: str


class WorkoutSetStartedMessage(BaseModel):

    type: Literal["set_started"] = "set_started"

    session_id: int

    set_id: int

    smoothing_mode: Literal[
        "raw",
        "landmark",
        "angle",
    ]

    progress: WorkoutProgressResponse


class WorkoutSessionDetectionMessage(BaseModel):

    type: Literal[
        "session_detection"
    ] = "session_detection"

    session_id: int

    set_id: int

    timestamp_ms: int = Field(ge=0)

    result: DetectionResult

    progress: WorkoutProgressResponse

    set_completed: bool = False

    workout_completed: bool = False


class WorkoutSessionStoppedMessage(BaseModel):

    type: Literal[
        "session_stopped"
    ] = "session_stopped"

    session_id: int

    set_id: int


class CoachFeedbackBatchMessage(BaseModel):

    type: Literal["coach_feedback"] = "coach_feedback"

    items: list[CoachFeedbackResponse] = Field(
        default_factory=list
    )
