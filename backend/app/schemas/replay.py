
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from app.schemas.pose import PoseFrame


class MissingPoseFrame(BaseModel):

    pose_detected: Literal[False]

    timestamp_ms: int = Field(ge=0)

    model_config = ConfigDict(extra="forbid")


class PoseSequence(BaseModel):

    name: str

    exercise_slug: str

    expected_reps: int = Field(ge=0)

    frames: list[
        PoseFrame | MissingPoseFrame
    ] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_frame_order(self):

        timestamps = [
            frame.timestamp_ms
            for frame in self.frames
        ]

        for previous, current in zip(
            timestamps,
            timestamps[1:],
        ):

            if current <= previous:

                raise ValueError(
                    "Frame timestamps must be strictly increasing"
                )

        return self


class BenchmarkResult(BaseModel):

    sequence_name: str

    exercise_slug: str

    smoothing_mode: Literal[
        "raw",
        "landmark",
        "angle",
    ]

    expected_reps: int

    predicted_reps: int

    absolute_error: int

    exact_match: bool

    total_frames: int

    valid_frames: int

    missing_frames: int

    valid_frame_ratio: float

    mean_latency_ms: float

    p95_latency_ms: float

    processing_fps: float
