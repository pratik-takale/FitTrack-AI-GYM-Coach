
from app.detectors.registry import create_detector

from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult


class OutOfOrderFrameError(ValueError):
    pass


class DetectionEngine:

    def __init__(self, exercise_slug: str):

        self._detector = create_detector(exercise_slug)

        self._last_timestamp_ms = None

    @property
    def exercise(self) -> str:

        return self._detector.exercise_slug

    @property
    def reps(self) -> int:

        return self._detector.reps

    @property
    def stage(self) -> str:

        return self._detector.stage

    def process(
        self,
        frame: PoseFrame,
    ) -> DetectionResult:

        if self._last_timestamp_ms is not None:

            if frame.timestamp_ms <= self._last_timestamp_ms:

                raise OutOfOrderFrameError(
                    "Duplicate or outdated pose frame"
                )

        result = self._detector.process(frame)

        self._last_timestamp_ms = frame.timestamp_ms

        return result

    def reset(self) -> None:

        self._detector.reset()

        self._last_timestamp_ms = None

    def switch_exercise(
        self,
        exercise_slug: str,
    ) -> None:

        if exercise_slug == self.exercise:
            return

        new_detector = create_detector(
            exercise_slug
        )

        self._detector = new_detector

        self._last_timestamp_ms = None

    def get_state(self) -> dict:

        return {
            "exercise": self.exercise,
            "reps": self.reps,
            "stage": self.stage,
        }
