
from typing import Literal

from pydantic import BaseModel, Field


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
