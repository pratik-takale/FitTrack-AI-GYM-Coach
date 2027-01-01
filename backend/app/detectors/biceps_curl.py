
from app.detectors.base_exercise import BaseExercise
from app.detectors.rep_counter import create_rep_counter
from app.core.exercise_config import get_exercise_config
from app.detectors.side_selector import StableSideSelector
from app.detectors.landmarks import LandmarkIndex as LM

from app.detectors.geometry import (
    joint_angle,
    get_point,
    signed_angle,
    angular_difference,
    torso_tilt,
)

from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult


class BicepsCurlDetector(BaseExercise):

    exercise_slug = "biceps_curl"

    CONFIG = get_exercise_config(exercise_slug)

    UP_THRESHOLD = CONFIG.lower_threshold
    DOWN_THRESHOLD = CONFIG.upper_threshold

    MIN_VISIBILITY = CONFIG.min_visibility

    ELBOW_DRIFT_THRESHOLD = (
    CONFIG.elbow_drift_threshold
)

    TORSO_TILT_THRESHOLD = (
    CONFIG.torso_tilt_threshold
)

    def __init__(self):

        super().__init__(
    counter=create_rep_counter(self.CONFIG)
)
        

        self.side_selector = StableSideSelector(
            left_indices=(
                LM.LEFT_SHOULDER,
                LM.LEFT_ELBOW,
                LM.LEFT_WRIST,
                LM.LEFT_HIP,
            ),
            right_indices=(
                LM.RIGHT_SHOULDER,
                LM.RIGHT_ELBOW,
                LM.RIGHT_WRIST,
                LM.RIGHT_HIP,
            ),
            min_visibility=self.MIN_VISIBILITY,
        )

        self._arm_baseline = None
        self._torso_baseline = None

    def _reset_baseline(self):

        self._arm_baseline = None
        self._torso_baseline = None

    def reset(self) -> None:

        super().reset()
        self.side_selector.reset()
        self._reset_baseline()

    def process(
        self,
        frame: PoseFrame,
    ) -> DetectionResult:

        side = self.side_selector.select(frame)

        if side is None:

            self._reset_baseline()

            return self.build_result(
                frame=frame,
                angle=None,
                issues=["LOW_LANDMARK_CONFIDENCE"],
            )

        if side == "left":

            shoulder = LM.LEFT_SHOULDER
            elbow = LM.LEFT_ELBOW
            wrist = LM.LEFT_WRIST
            hip = LM.LEFT_HIP

        else:

            shoulder = LM.RIGHT_SHOULDER
            elbow = LM.RIGHT_ELBOW
            wrist = LM.RIGHT_WRIST
            hip = LM.RIGHT_HIP

        elbow_angle = joint_angle(
            frame,
            shoulder,
            elbow,
            wrist,
            self.MIN_VISIBILITY,
        )

        upper_arm_angle = signed_angle(
            get_point(frame, hip),
            get_point(frame, shoulder),
            get_point(frame, elbow),
        )

        current_torso_tilt = torso_tilt(
            get_point(frame, shoulder),
            get_point(frame, hip),
        )

        if (
            elbow_angle is None
            or upper_arm_angle is None
            or current_torso_tilt is None
        ):

            self._reset_baseline()

            return self.build_result(
                frame=frame,
                angle=None,
                issues=["INVALID_JOINT_GEOMETRY"],
            )

        result = self.build_result(
            frame=frame,
            angle=elbow_angle,
            metrics={
                "side": side,
                "elbow_angle": round(elbow_angle, 1),
                "upper_arm_angle": round(upper_arm_angle, 1),
                "torso_tilt": round(current_torso_tilt, 1),
            },
        )

        # Clear calibration if tracking loses
        # the confirmed starting position.
        if result.stage == "waiting":
            self._reset_baseline()

        # Capture baseline after the initial
        # starting position has been confirmed.
        if (
            result.stage == "start"
            and elbow_angle >= self.DOWN_THRESHOLD
            and self._arm_baseline is None
        ):

            self._arm_baseline = upper_arm_angle
            self._torso_baseline = current_torso_tilt

        elbow_drift = None
        torso_change = None

        shoulder_status = "CALIBRATING"
        swing_status = "CALIBRATING"

        if self._arm_baseline is not None:

            elbow_drift = angular_difference(
                upper_arm_angle,
                self._arm_baseline,
            )

            if elbow_drift > self.ELBOW_DRIFT_THRESHOLD:

                shoulder_status = "ELBOW_DRIFTING"

                result.issues.append(
                    "UPPER_ARM_DRIFT"
                )

            else:

                shoulder_status = "STABLE"

        if self._torso_baseline is not None:

            torso_change = angular_difference(
                current_torso_tilt,
                self._torso_baseline,
            )

            if torso_change > self.TORSO_TILT_THRESHOLD:

                swing_status = "TILT_CHANGED"

                result.issues.append(
                    "TORSO_TILT_CHANGE"
                )

            else:

                swing_status = "STABLE"

        result.metrics.update({
            "elbow_drift": (
                round(elbow_drift, 1)
                if elbow_drift is not None
                else None
            ),

            "torso_tilt_change": (
                round(torso_change, 1)
                if torso_change is not None
                else None
            ),

            "shoulder_status": shoulder_status,

            "swing_status": swing_status,
        })

        return result
