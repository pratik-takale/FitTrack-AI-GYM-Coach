from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class WorkoutSessionStatus(str, Enum):

    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class WorkoutSetStatus(str, Enum):

    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class WorkoutCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    exercise_slug: str = Field(
        min_length=1,
        max_length=50,
        pattern=r"^[a-z][a-z0-9_]*$",
    )

    target_sets: int = Field(
        ge=1,
        le=20,
        strict=True,
    )

    reps_per_set: int = Field(
        ge=1,
        le=100,
        strict=True,
    )


class WorkoutSetResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    session_id: int

    exercise_id: int

    set_number: int = Field(ge=1)

    target_reps: int = Field(ge=1)

    completed_reps: int = Field(ge=0)

    duration_seconds: float = Field(ge=0)

    status: WorkoutSetStatus

    started_at: datetime | None = None

    completed_at: datetime | None = None

    created_at: datetime


class WorkoutSessionResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    user_id: int

    status: WorkoutSessionStatus

    started_at: datetime

    completed_at: datetime | None = None

    workout_sets: list[WorkoutSetResponse]


class WorkoutProgressResponse(BaseModel):

    session_id: int

    exercise_slug: str

    status: WorkoutSessionStatus

    target_sets: int = Field(ge=1)

    sets_completed: int = Field(ge=0)

    current_set_number: int | None = Field(
        default=None,
        ge=1,
    )

    current_set_reps: int = Field(ge=0)

    reps_per_set: int = Field(ge=1)

    total_reps: int = Field(ge=0)

    progress_percent: float = Field(
        ge=0,
        le=100,
    )


class WorkoutHistoryResponse(BaseModel):

    items: list[WorkoutSessionResponse]

    total: int = Field(ge=0)

    page: int = Field(ge=1)

    page_size: int = Field(ge=1, le=100)