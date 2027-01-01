
from abc import ABC, abstractmethod

from app.detectors.rep_counter import RepCounter
from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult


class BaseExercise(ABC):

    exercise_slug: str

    def __init__(self, counter: RepCounter):

        self.counter = counter

    @property
    def reps(self) -> int:

        return self.counter.reps

    @property
    def stage(self) -> str:

        return self.counter.stage.value

    def reset(self) -> None:

        self.counter.reset()

    def build_result(
        self,
        frame: PoseFrame,
        angle: float | None,
        metrics: dict | None = None,
        issues: list[str] | None = None,
    ) -> DetectionResult:

        rep_completed = self.counter.update(
            angle=angle,
            timestamp_ms=frame.timestamp_ms,
        )

        return DetectionResult(
            exercise=self.exercise_slug,
            reps=self.reps,
            stage=self.stage,
            pose_valid=angle is not None,
            rep_completed=rep_completed,
            metrics=metrics or {},
            issues=issues or [],
        )

    @abstractmethod
    def process(
        self,
        frame: PoseFrame,
    ) -> DetectionResult:

        pass
