
from dataclasses import dataclass

from app.schemas.detection import FormIssueEvent
from app.core.exercise_config import processing_config


FORM_ISSUE_CODES = frozenset({
    "HIP_BELOW_BODY_LINE",
    "HIP_ABOVE_BODY_LINE",
    "UPPER_ARM_DRIFT",
    "TORSO_TILT_CHANGE",
})


@dataclass
class IssueState:
    first_seen: int
    frames: int = 1


class FormIssueFilter:

    def __init__(
        self,
        min_duration_ms: int = processing_config.form_issue_duration_ms,
        min_frames: int = processing_config.form_issue_min_frames,
        cooldown_ms: int = processing_config.feedback_cooldown_ms,
        max_frame_gap_ms: int = processing_config.max_frame_gap_ms,
    ):
        self.min_duration_ms = min_duration_ms
        self.min_frames = min_frames
        self.cooldown_ms = cooldown_ms
        self.max_frame_gap_ms = max_frame_gap_ms

        self.reset()

    def reset(self) -> None:
        self._pending = {}
        self._last_emitted = {}
        self._last_timestamp = None

    def clear_pending(self) -> None:
        self._pending.clear()

    def update(
        self,
        issues: list[str],
        timestamp_ms: int,
        eligible: bool = True,
    ) -> tuple[list[str], list[FormIssueEvent]]:

        if self._last_timestamp is not None:

            if timestamp_ms <= self._last_timestamp:
                raise ValueError(
                    "Duplicate or outdated timestamp"
                )

            if (
                timestamp_ms - self._last_timestamp
                > self.max_frame_gap_ms
            ):
                self.clear_pending()

        self._last_timestamp = timestamp_ms

        if not eligible:
            self.clear_pending()
            return [], []

        current_issues = (
            set(issues) & FORM_ISSUE_CODES
        )

        # Remove issues that are no longer present.
        for code in list(self._pending):

            if code not in current_issues:
                del self._pending[code]

        confirmed = []
        events = []

        for code in sorted(current_issues):

            if code not in self._pending:
                self._pending[code] = IssueState(
                    first_seen=timestamp_ms
                )
            else:
                self._pending[code].frames += 1

            state = self._pending[code]

            duration = (
                timestamp_ms - state.first_seen
            )

            if (
                duration < self.min_duration_ms
                or state.frames < self.min_frames
            ):
                continue

            confirmed.append(code)

            last_emitted = self._last_emitted.get(code)

            if (
                last_emitted is None
                or timestamp_ms - last_emitted
                >= self.cooldown_ms
            ):
                events.append(
                    FormIssueEvent(
                        code=code,
                        timestamp_ms=timestamp_ms,
                        duration_ms=duration,
                    )
                )

                self._last_emitted[code] = timestamp_ms

        return confirmed, events
