
from pydantic import BaseModel, ConfigDict, Field


class PoseLandmark(BaseModel):
    x: float
    y: float
    z: float = 0.0

    visibility: float = Field(
        ge=0.0,
        le=1.0,
    )

    presence: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
    )

    model_config = ConfigDict(
        allow_inf_nan=False,
        extra="forbid",
    )


class PoseFrame(BaseModel):
    landmarks: list[PoseLandmark] = Field(
        min_length=33,
        max_length=33,
    )

    frame_width: int = Field(
        gt=0,
        le=8192,
    )

    frame_height: int = Field(
        gt=0,
        le=8192,
    )

    timestamp_ms: int = Field(ge=0)

    model_config = ConfigDict(extra="forbid")
