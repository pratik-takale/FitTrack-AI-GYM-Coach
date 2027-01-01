
import math

from enum import Enum
from app.core.exercise_config import (
    ExerciseConfig,
    processing_config,
)

class RepStage(str, Enum):
    WAITING = "waiting"
    START = "start"
    ACTIVE = "active"


class RepCounter:

    def __init__(
        self,
        lower_threshold: float,
        upper_threshold: float,
        start_is_high: bool = True,
        stable_frames: int = 3,
        min_rep_duration_ms: int = 400,
        max_frame_gap_ms: int = 500,
    ):

        if not 0 <= lower_threshold < upper_threshold <= 180:
            raise ValueError("Invalid angle thresholds")

        if stable_frames < 1:
            raise ValueError("stable_frames must be positive")

        if min_rep_duration_ms < 0 or max_frame_gap_ms <= 0:
            raise ValueError("Invalid timing configuration")

        self.lower_threshold = lower_threshold
        self.upper_threshold = upper_threshold
        self.start_is_high = start_is_high

        self.stable_frames = stable_frames
        self.min_rep_duration_ms = min_rep_duration_ms
        self.max_frame_gap_ms = max_frame_gap_ms

        self.reset()

    def reset(self) -> None:

        self.reps = 0
        self._last_timestamp = None

        self._reset_cycle()

    def _reset_cycle(self) -> None:

        self.stage = RepStage.WAITING

        self._candidate = None
        self._candidate_count = 0
        self._cycle_started_at = None

    def _get_zone(self, angle: float) -> str:

        if angle >= self.upper_threshold:
            return "start" if self.start_is_high else "active"

        if angle <= self.lower_threshold:
            return "active" if self.start_is_high else "start"

        return "transition"

    def update(
        self,
        angle: float | None,
        timestamp_ms: int,
    ) -> bool:

        # Ignore duplicate or outdated frames
        if self._last_timestamp is not None:

            if timestamp_ms <= self._last_timestamp:
                return False

            if (
                timestamp_ms - self._last_timestamp
                > self.max_frame_gap_ms
            ):
                self._reset_cycle()

        self._last_timestamp = timestamp_ms

        # Invalid pose resets the partial movement,
        # but preserves completed repetitions.
        if (
            angle is None
            or not math.isfinite(angle)
            or not 0 <= angle <= 180
        ):
            self._reset_cycle()
            return False

        zone = self._get_zone(angle)

        # Start timing when movement leaves
        # the confirmed starting position.
        if self.stage == RepStage.START:

            if zone == "start":
                self._cycle_started_at = None

            elif self._cycle_started_at is None:
                self._cycle_started_at = timestamp_ms

        # Require consecutive frames in the same zone
        if zone != self._candidate:
            self._candidate = zone
            self._candidate_count = 1
        else:
            self._candidate_count += 1

        if self._candidate_count < self.stable_frames:
            return False

        # Confirm initial position
        if self.stage == RepStage.WAITING:

            if zone == "start":
                self.stage = RepStage.START

        # Confirm opposite position
        elif self.stage == RepStage.START:

            if zone == "active":
                self.stage = RepStage.ACTIVE

        # Return to starting position
        elif self.stage == RepStage.ACTIVE:

            if zone == "start":

                started_at = self._cycle_started_at

                self.stage = RepStage.START
                self._cycle_started_at = None

                if started_at is not None:

                    duration = timestamp_ms - started_at

                    if duration >= self.min_rep_duration_ms:
                        self.reps += 1
                        return True

        return False

def create_rep_counter(
    config: ExerciseConfig,
) -> RepCounter:

    return RepCounter(
        lower_threshold=config.lower_threshold,

        upper_threshold=config.upper_threshold,

        start_is_high=config.start_is_high,

        stable_frames=config.stable_frames,

        min_rep_duration_ms=config.min_rep_duration_ms,

        max_frame_gap_ms=(
            processing_config.max_frame_gap_ms
        ),
    )
