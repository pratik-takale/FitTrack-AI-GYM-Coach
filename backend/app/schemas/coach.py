from datetime import datetime, timezone
from enum import Enum
from typing import Literal
from uuid import UUID, uuid4

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class CoachEventType(str, Enum):

    WORKOUT_STARTED = "workout_started"

    SET_STARTED = "set_started"

    SET_COMPLETED = "set_completed"

    WORKOUT_COMPLETED = "workout_completed"

    FORM_ISSUE = "form_issue"

    NO_POSE_DETECTED = "no_pose_detected"


class FormIssueCode(str, Enum):

    HIP_BELOW_BODY_LINE = "HIP_BELOW_BODY_LINE"

    HIP_ABOVE_BODY_LINE = "HIP_ABOVE_BODY_LINE"

    UPPER_ARM_DRIFT = "UPPER_ARM_DRIFT"

    TORSO_TILT_CHANGE = "TORSO_TILT_CHANGE"


class CoachEvent(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    event_id: UUID = Field(default_factory=uuid4)

    event_type: CoachEventType

    session_id: int = Field(gt=0)

    set_id: int = Field(gt=0)

    exercise_slug: Literal[
        "squat",
        "pushup",
        "biceps_curl",
        "shoulder_press",
        "lunges",
    ]

    set_number: int = Field(ge=1)

    target_sets: int = Field(ge=1, le=20)

    sets_completed: int = Field(ge=0)

    completed_reps: int = Field(ge=0)

    target_reps: int = Field(ge=1, le=100)

    issue_code: FormIssueCode | None = None

    @model_validator(mode="after")
    def validate_event(self):

        if self.completed_reps > self.target_reps:

            raise ValueError(
                "Completed reps cannot exceed target reps"
            )

        if self.sets_completed > self.target_sets:

            raise ValueError(
                "Completed sets cannot exceed target sets"
            )

        if self.set_number > self.target_sets:

            raise ValueError(
                "Invalid set number"
            )

        if self.event_type == CoachEventType.FORM_ISSUE:

            if self.issue_code is None:

                raise ValueError(
                    "Form issue event requires issue code"
                )

        elif self.issue_code is not None:

            raise ValueError(
                "Issue code is only allowed for form events"
            )

        if self.event_type in (
            CoachEventType.SET_COMPLETED,
            CoachEventType.WORKOUT_COMPLETED,
        ):

            if self.completed_reps != self.target_reps:

                raise ValueError(
                    "Set target has not been reached"
                )

        if (
            self.event_type
            == CoachEventType.WORKOUT_COMPLETED
        ):

            if self.sets_completed != self.target_sets:

                raise ValueError(
                    "Workout is not completed"
                )

        return self


class CoachGeneratedText(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    message: str = Field(
        min_length=1,
        max_length=180,
    )

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str):

        if "\n" in value or "\r" in value:

            raise ValueError(
                "Feedback must be a single paragraph"
            )

        return value


class CoachFeedbackResponse(CoachGeneratedText):

    event_id: UUID

    session_id: int

    set_id: int

    event_type: CoachEventType

    source: Literal["llm", "fallback"]

    model_name: str | None = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )
class CoachFeedbackRecord(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    event_id: UUID | None = None

    session_id: int

    set_id: int | None = None

    event: str

    feedback: str

    source: Literal["llm", "fallback"] | None = None

    model_name: str | None = None

    created_at: datetime

class CoachHistoryResponse(BaseModel):

    items: list[CoachFeedbackRecord]

    total: int = Field(ge=0)

    page: int = Field(ge=1)

    page_size: int = Field(ge=1, le=100)