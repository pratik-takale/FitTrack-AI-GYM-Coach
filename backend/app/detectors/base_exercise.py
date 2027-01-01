
from abc import ABC, abstractmethod

from app.detectors.rep_counter import RepCounter
from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult
from app.processing.angle_smoother import AngleSmoother
from app.core.exercise_config import processing_config


class BaseExercise(ABC):

    exercise_slug: str

    def __init__(self, counter: RepCounter):
        self.counter = counter
        self._angle_tracker = AngleSmoother(enabled=False)

    @property
    def reps(self) -> int:
        return self.counter.reps

    @property
    def stage(self) -> str:
        return self.counter.stage.value

    def reset(self) -> None:
        self.counter.reset()
        self._angle_tracker.reset()

    def build_result(
        self,
        frame: PoseFrame,
        angle: float | None,
        metrics: dict | None = None,
        issues: list[str] | None = None,
    ) -> DetectionResult:

        counting_angle = self._angle_tracker.update(
            angle=angle,
            timestamp_ms=frame.timestamp_ms,
        )

        rep_completed = self.counter.update(
            angle=counting_angle,
            timestamp_ms=frame.timestamp_ms,
        )

        result_metrics = dict(metrics or {})

        velocity = (
            self._angle_tracker.velocity_deg_s
            if counting_angle is not None
            else None
        )

        result_metrics.update({
            "raw_counting_angle": (
                round(angle, 2) if angle is not None else None
            ),
            "counting_angle": (
                round(counting_angle, 2)
                if counting_angle is not None
                else None
            ),
            "angular_velocity_deg_s": (
                round(velocity, 2)
                if velocity is not None
                else None
            ),
        })

        return DetectionResult(
            exercise=self.exercise_slug,
            reps=self.reps,
            stage=self.stage,
            pose_valid=counting_angle is not None,
            rep_completed=rep_completed,
            metrics=result_metrics,
            issues=issues or [],
        )

    @abstractmethod
    def process(self, frame: PoseFrame) -> DetectionResult:
        pass

    def configure_angle_smoothing(
        self,
        enabled: bool,
        max_frame_gap_ms: int = processing_config.max_frame_gap_ms,
    ) -> None:

        self._angle_tracker = AngleSmoother(
            enabled=enabled,
            max_frame_gap_ms=max_frame_gap_ms,
        )

        self.counter.max_frame_gap_ms = max_frame_gap_ms

        self.reset()

    def reset_tracking(self) -> None:
        """
        Interrupt the current movement while preserving
        previously completed repetitions.
        """

        completed_reps = self.counter.reps

        self.reset()

        self.counter.reps = completed_reps
