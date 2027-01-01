
import math

from app.schemas.pose import PoseFrame, PoseLandmark
from app.core.exercise_config import processing_config


class LandmarkSmoother:

    def __init__(
        self,
        time_constant_ms: float = processing_config.landmark_smoothing_ms,
        min_visibility: float = processing_config.min_visibility,
        max_frame_gap_ms: int = processing_config.max_frame_gap_ms,
    ):
        self.time_constant_ms = time_constant_ms
        self.min_visibility = min_visibility
        self.max_frame_gap_ms = max_frame_gap_ms

        self.reset()

    def reset(self) -> None:
        self._previous = [None] * 33
        self._last_timestamp = None
        self._frame_dimensions = None

    def _is_valid(
        self,
        landmark: PoseLandmark,
    ) -> bool:

        if landmark.visibility < self.min_visibility:
            return False

        if (
            landmark.presence is not None
            and landmark.presence < self.min_visibility
        ):
            return False

        return (
            0 <= landmark.x <= 1
            and 0 <= landmark.y <= 1
        )

    def process(
        self,
        frame: PoseFrame,
    ) -> PoseFrame:

        timestamp = frame.timestamp_ms

        dimensions = (
            frame.frame_width,
            frame.frame_height,
        )

        if self._last_timestamp is not None:

            if timestamp <= self._last_timestamp:
                raise ValueError(
                    "Duplicate or outdated frame"
                )

            delta_ms = timestamp - self._last_timestamp

            if (
                delta_ms > self.max_frame_gap_ms
                or dimensions != self._frame_dimensions
            ):
                self.reset()

        if self._last_timestamp is None:
            alpha = 1.0

        else:
            delta_ms = timestamp - self._last_timestamp

            alpha = 1 - math.exp(
                -delta_ms / self.time_constant_ms
            )

        smoothed_landmarks = []

        for index, landmark in enumerate(frame.landmarks):

            if not self._is_valid(landmark):
                self._previous[index] = None
                smoothed_landmarks.append(landmark)
                continue

            current = (
                landmark.x,
                landmark.y,
                landmark.z,
            )

            previous = self._previous[index]

            if previous is None:
                smoothed = current

            else:
                smoothed = tuple(
                    alpha * new + (1 - alpha) * old
                    for new, old in zip(current, previous)
                )

            self._previous[index] = smoothed

            smoothed_landmarks.append(
                landmark.model_copy(
                    update={
                        "x": smoothed[0],
                        "y": smoothed[1],
                        "z": smoothed[2],
                    }
                )
            )

        self._last_timestamp = timestamp
        self._frame_dimensions = dimensions

        return frame.model_copy(
            update={
                "landmarks": smoothed_landmarks
            }
        )
