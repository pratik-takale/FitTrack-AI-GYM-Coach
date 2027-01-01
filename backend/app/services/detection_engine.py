
from app.detectors.registry import create_detector

from app.processing.landmark_smoother import LandmarkSmoother
from app.processing.confidence import calculate_confidence
from app.processing.form_issue_filter import FormIssueFilter

from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult

from app.core.exercise_config import (
    processing_config,
    get_exercise_config,
)


class OutOfOrderFrameError(ValueError):
    pass


class DetectionEngine:

    def __init__(
        self,
        exercise_slug: str,
        smoothing_enabled: bool = True,
        angle_smoothing_enabled: bool = False,
        max_frame_gap_ms: int = processing_config.max_frame_gap_ms,
    ):

        if smoothing_enabled and angle_smoothing_enabled:
            raise ValueError(
                "Enable only one smoothing mode"
            )

        if max_frame_gap_ms <= 0:
            raise ValueError(
                "max_frame_gap_ms must be positive"
            )

        config = get_exercise_config(exercise_slug)

        self._angle_smoothing_enabled = angle_smoothing_enabled
        self._max_frame_gap_ms = max_frame_gap_ms

        self._detector = create_detector(exercise_slug)

        self._detector.configure_angle_smoothing(
            angle_smoothing_enabled,
            max_frame_gap_ms=max_frame_gap_ms,
        )

        self._smoother = (
            LandmarkSmoother(
                min_visibility=config.min_visibility,
                max_frame_gap_ms=max_frame_gap_ms,
            )
            if smoothing_enabled
            else None
        )

        self._issue_filter = FormIssueFilter(
            max_frame_gap_ms=max_frame_gap_ms,
        )

        self._last_timestamp_ms = None
        self._last_frame_dimensions = None
        self._recovering = False

    # ---------------------------------
    # Properties
    # ---------------------------------

    @property
    def exercise(self) -> str:
        return self._detector.exercise_slug

    @property
    def reps(self) -> int:
        return self._detector.reps

    @property
    def stage(self) -> str:
        return self._detector.stage

    # ---------------------------------
    # Timestamp validation
    # ---------------------------------

    def _validate_timestamp(
        self,
        timestamp_ms: int,
    ) -> None:

        if timestamp_ms < 0:
            raise ValueError(
                "Timestamp must be nonnegative"
            )

        if self._last_timestamp_ms is not None:

            if timestamp_ms <= self._last_timestamp_ms:
                raise OutOfOrderFrameError(
                    "Duplicate or outdated pose frame"
                )

    # ---------------------------------
    # Tracking recovery
    # ---------------------------------

    def _interrupt_tracking(self) -> None:

        self._detector.reset_tracking()

        if self._smoother is not None:
            self._smoother.reset()

        self._issue_filter.clear_pending()

        self._recovering = True

    # ---------------------------------
    # Process pose frame
    # ---------------------------------

    def process(
        self,
        frame: PoseFrame,
    ) -> DetectionResult:

        self._validate_timestamp(frame.timestamp_ms)

        dimensions = (
            frame.frame_width,
            frame.frame_height,
        )

        if self._last_timestamp_ms is not None:

            frame_gap = (
                frame.timestamp_ms
                - self._last_timestamp_ms
            )

            resolution_changed = (
                self._last_frame_dimensions is not None
                and dimensions != self._last_frame_dimensions
            )

            if (
                frame_gap > self._max_frame_gap_ms
                or resolution_changed
            ):
                self._interrupt_tracking()

        processed_frame = (
            self._smoother.process(frame)
            if self._smoother is not None
            else frame
        )

        result = self._detector.process(processed_frame)

        selected_side = result.metrics.get("side")

        result.landmark_confidence = calculate_confidence(
            frame=frame,
            exercise_slug=self.exercise,
            selected_side=(
                selected_side
                if selected_side in ("left", "right")
                else None
            ),
        )

        result.pose_detected = True

        if not result.pose_valid:

            self._interrupt_tracking()

            confidence = result.landmark_confidence

            if confidence.level == "low":
                result.tracking_status = "low_confidence"
            else:
                result.tracking_status = "invalid_pose"

        elif result.stage == "waiting":

            result.tracking_status = (
                "recovering"
                if self._recovering
                else "initializing"
            )

        else:

            result.tracking_status = "tracking"
            self._recovering = False

        # Filter form issues and generate confirmed events.
        confirmed_issues, form_events = self._issue_filter.update(
            issues=result.issues,
            timestamp_ms=frame.timestamp_ms,
            eligible=(
                result.pose_valid
                and result.tracking_status == "tracking"
            ),
        )

        result.confirmed_form_issues = confirmed_issues
        result.form_events = form_events

        self._last_timestamp_ms = frame.timestamp_ms
        self._last_frame_dimensions = dimensions

        return result

    # ---------------------------------
    # Missing pose
    # ---------------------------------

    def process_missing_pose(
        self,
        timestamp_ms: int,
    ) -> DetectionResult:

        self._validate_timestamp(timestamp_ms)

        self._interrupt_tracking()

        self._last_timestamp_ms = timestamp_ms
        self._last_frame_dimensions = None

        return DetectionResult(
            exercise=self.exercise,
            reps=self.reps,
            stage=self.stage,
            pose_valid=False,
            pose_detected=False,
            tracking_status="no_pose",
            rep_completed=False,
            landmark_confidence=None,
            metrics={},
            issues=["NO_POSE_DETECTED"],
        )

    # ---------------------------------
    # Reset engine
    # ---------------------------------

    def reset(self) -> None:

        self._detector.reset()

        if self._smoother is not None:
            self._smoother.reset()

        self._last_timestamp_ms = None
        self._last_frame_dimensions = None
        self._recovering = False

        self._issue_filter.reset()

    # ---------------------------------
    # Switch exercise
    # ---------------------------------

    def switch_exercise(
        self,
        exercise_slug: str,
    ) -> None:

        if exercise_slug == self.exercise:
            return

        config = get_exercise_config(exercise_slug)

        new_detector = create_detector(exercise_slug)

        new_detector.configure_angle_smoothing(
            self._angle_smoothing_enabled,
            max_frame_gap_ms=self._max_frame_gap_ms,
        )

        self._detector = new_detector

        if self._smoother is not None:
            self._smoother.min_visibility = config.min_visibility

        self.reset()

    # ---------------------------------
    # Get current engine state
    # ---------------------------------

    def get_state(self) -> dict:

        return {
            "exercise": self.exercise,
            "reps": self.reps,
            "stage": self.stage,
        }
