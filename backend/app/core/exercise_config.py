
from types import MappingProxyType

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)
from app.core.exceptions import UnsupportedExerciseError


class ProcessingConfig(BaseModel):

    min_visibility: float = Field(
        default=0.7,
        ge=0,
        le=1,
    )

    high_confidence: float = Field(
        default=0.9,
        ge=0,
        le=1,
    )

    landmark_smoothing_ms: float = Field(
        default=75.0,
        gt=0,
    )

    angle_smoothing_ms: float = Field(
        default=60.0,
        gt=0,
    )

    max_frame_gap_ms: int = Field(
        default=500,
        gt=0,
    )

    form_issue_duration_ms: int = Field(
        default=350,
        ge=0,
    )

    form_issue_min_frames: int = Field(
        default=3,
        ge=1,
    )

    feedback_cooldown_ms: int = Field(
        default=5000,
        ge=0,
    )

    model_config = ConfigDict(frozen=True)

    @model_validator(mode="after")
    def validate_confidence(self):

        if self.high_confidence < self.min_visibility:

            raise ValueError(
                "Invalid confidence thresholds"
            )

        return self


processing_config = ProcessingConfig()


class ExerciseConfig(BaseModel):

    lower_threshold: float = Field(
        ge=0,
        le=180,
    )

    upper_threshold: float = Field(
        ge=0,
        le=180,
    )

    start_is_high: bool = True

    stable_frames: int = Field(
        default=3,
        ge=1,
    )

    min_rep_duration_ms: int = Field(
        default=400,
        ge=0,
    )

    min_visibility: float = Field(
        default=processing_config.min_visibility,
        ge=0,
        le=1,
    )

    hip_deviation_tolerance: float = Field(
        default=0.06,
        ge=0,
        le=1,
    )

    elbow_drift_threshold: float = Field(
        default=15,
        ge=0,
        le=180,
    )

    torso_tilt_threshold: float = Field(
        default=15,
        ge=0,
        le=180,
    )

    overhead_threshold: float = Field(
        default=140,
        ge=0,
        le=180,
    )

    min_arm_elevation: float = Field(
        default=45,
        ge=0,
        le=180,
    )

    min_wrist_elevation: float = Field(
        default=90,
        ge=0,
        le=180,
    )

    max_torso_tilt: float = Field(
        default=45,
        ge=0,
        le=180,
    )

    min_stance_ratio: float = Field(
        default=0.30,
        ge=0,
        le=1,
    )

    body_straight_threshold: float = 160

    body_bend_threshold: float = 140

    near_extension_threshold: float = 130

    min_leg_angle_difference: float = 8

    model_config = ConfigDict(frozen=True)

    @model_validator(mode="after")
    def validate_thresholds(self):

        if self.lower_threshold >= self.upper_threshold:

            raise ValueError(
                "Lower threshold must be less than upper threshold"
            )

        return self


EXERCISE_CONFIGS = MappingProxyType({

    "squat": ExerciseConfig(
        lower_threshold=100,
        upper_threshold=160,
    ),

    "pushup": ExerciseConfig(
        lower_threshold=90,
        upper_threshold=160,
    ),

    "biceps_curl": ExerciseConfig(
        lower_threshold=50,
        upper_threshold=160,
    ),

    "shoulder_press": ExerciseConfig(
        lower_threshold=90,
        upper_threshold=160,
        start_is_high=False,
    ),

    "lunges": ExerciseConfig(
        lower_threshold=100,
        upper_threshold=160,
    ),
})

def get_exercise_config(
    exercise_slug: str,
) -> ExerciseConfig:

    config = EXERCISE_CONFIGS.get(exercise_slug)

    if config is None:
        raise UnsupportedExerciseError(
            f"Unsupported exercise: {exercise_slug}"
        )

    return config