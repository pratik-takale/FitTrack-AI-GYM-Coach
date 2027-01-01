
from typing import Literal

from pydantic import BaseModel, Field

class LandmarkConfidence(BaseModel):

    score: float = Field(
        ge=0.0,
        le=1.0,
    )

    level: Literal[
        "high",
        "medium",
        "low",
    ]

    required_count: int = Field(ge=0)

    visible_count: int = Field(ge=0)

    evaluated_side: Literal[
        "left",
        "right",
        "both",
    ]

class FormIssueEvent(BaseModel):

    code: str

    timestamp_ms: int = Field(ge=0)

    duration_ms: int = Field(ge=0)
class DetectionResult(BaseModel):

    exercise: str

    reps: int = Field(ge=0)

    stage: Literal[
        "waiting",
        "start",
        "active",
    ]

    pose_valid: bool

    rep_completed: bool = False

    metrics: dict[
        str, float | int | str | bool | None
    ] = Field(default_factory=dict)

    issues: list[str] = Field(default_factory=list)
    landmark_confidence: LandmarkConfidence | None = None
    pose_detected: bool = True

    tracking_status: Literal[
    "initializing",
    "tracking",
    "recovering",
    "low_confidence",
    "invalid_pose",
    "no_pose",
] = "initializing"
    confirmed_form_issues: list[str] = Field(
    default_factory=list
)

    form_events: list[FormIssueEvent] = Field(
    default_factory=list
)