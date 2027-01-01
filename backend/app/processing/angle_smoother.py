
import math

from app.core.exercise_config import processing_config


class AngleSmoother:

    def __init__(
        self,
        enabled: bool = True,
        time_constant_ms: float = processing_config.angle_smoothing_ms,
        max_frame_gap_ms: int = processing_config.max_frame_gap_ms,
    ):
        self.enabled = enabled
        self.time_constant_ms = time_constant_ms
        self.max_frame_gap_ms = max_frame_gap_ms

        self.reset()

    def reset(self) -> None:
        self._previous_angle = None
        self._last_timestamp = None
        self.velocity_deg_s = None

    def update(
        self,
        angle: float | None,
        timestamp_ms: int,
    ) -> float | None:

        previous_timestamp = self._last_timestamp

        if previous_timestamp is not None:
            if timestamp_ms <= previous_timestamp:
                return None

            if (
                timestamp_ms - previous_timestamp
                > self.max_frame_gap_ms
            ):
                self.reset()
                previous_timestamp = None

        self._last_timestamp = timestamp_ms

        if (
            angle is None
            or not math.isfinite(angle)
            or not 0 <= angle <= 180
        ):
            self._previous_angle = None
            self.velocity_deg_s = None
            return None

        previous_angle = self._previous_angle

        if (
            previous_angle is None
            or previous_timestamp is None
        ):
            smoothed_angle = angle
            self.velocity_deg_s = None

        else:
            delta_ms = timestamp_ms - previous_timestamp

            if self.enabled:
                alpha = 1 - math.exp(
                    -delta_ms / self.time_constant_ms
                )

                smoothed_angle = (
                    alpha * angle
                    + (1 - alpha) * previous_angle
                )
            else:
                smoothed_angle = angle

            self.velocity_deg_s = (
                smoothed_angle - previous_angle
            ) / (delta_ms / 1000)

        self._previous_angle = smoothed_angle

        return smoothed_angle
