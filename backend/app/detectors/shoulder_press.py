
from app.detectors.base_exercise import BaseExercise
from app.detectors.rep_counter import create_rep_counter
from app.core.exercise_config import get_exercise_config
from app.detectors.side_selector import StableSideSelector
from app.detectors.landmarks import LandmarkIndex as LM

from app.detectors.geometry import (
    joint_angle,
    get_point,
    torso_tilt,
    angular_difference,
)

from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult


class ShoulderPressDetector(BaseExercise):

    exercise_slug = "shoulder_press"

    CONFIG = get_exercise_config(exercise_slug)

    UP_THRESHOLD = CONFIG.upper_threshold
    DOWN_THRESHOLD = CONFIG.lower_threshold

    MIN_VISIBILITY = CONFIG.min_visibility

    OVERHEAD_THRESHOLD = CONFIG.overhead_threshold

    MIN_ARM_ELEVATION = CONFIG.min_arm_elevation
    MIN_WRIST_ELEVATION = CONFIG.min_wrist_elevation

    TORSO_TILT_THRESHOLD = CONFIG.torso_tilt_threshold
    MAX_TORSO_TILT = CONFIG.max_torso_tilt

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

        self._torso_baseline = None

    def reset(self) -> None:

        super().reset()
        self.side_selector.reset()

        self._torso_baseline = None

    def process(
        self,
        frame: PoseFrame,
    ) -> DetectionResult:

        side = self.side_selector.select(frame)

        if side is None:

            self._torso_baseline = None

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

        upper_arm_elevation = joint_angle(
            frame,
            hip,
            shoulder,
            elbow,
            self.MIN_VISIBILITY,
        )

        wrist_elevation = joint_angle(
            frame,
            hip,
            shoulder,
            wrist,
            self.MIN_VISIBILITY,
        )

        current_torso_tilt = torso_tilt(
            get_point(frame, shoulder),
            get_point(frame, hip),
        )

        if (
            elbow_angle is None
            or upper_arm_elevation is None
            or wrist_elevation is None
            or current_torso_tilt is None
        ):

            self._torso_baseline = None

            return self.build_result(
                frame=frame,
                angle=None,
                issues=["INVALID_JOINT_GEOMETRY"],
            )

        issues = []

        counting_angle = elbow_angle

        overhead_valid = (
            upper_arm_elevation >= self.OVERHEAD_THRESHOLD
            and wrist_elevation >= self.OVERHEAD_THRESHOLD
        )

        press_position_valid = (
            upper_arm_elevation >= self.MIN_ARM_ELEVATION
            and wrist_elevation >= self.MIN_WRIST_ELEVATION
            and abs(current_torso_tilt) <= self.MAX_TORSO_TILT
        )

        if not press_position_valid:

            counting_angle = None

            extension_status = "OUTSIDE_PRESS_POSITION"

            issues.append("INVALID_PRESS_POSITION")

        elif elbow_angle >= self.UP_THRESHOLD:

            if overhead_valid:

                extension_status = "FULL_EXTENSION"

            else:

                counting_angle = None

                extension_status = "NOT_OVERHEAD"

                issues.append("EXTENSION_NOT_OVERHEAD")

        elif elbow_angle >= self.CONFIG.near_extension_threshold:

            extension_status = "NEARLY_EXTENDED"

        elif elbow_angle > self.DOWN_THRESHOLD:

            extension_status = "PRESSING"

        else:

            extension_status = "START_POSITION"

        result = self.build_result(
            frame=frame,
            angle=counting_angle,
            metrics={
                "side": side,

                "elbow_angle": round(elbow_angle, 1),

                "upper_arm_elevation": round(
                    upper_arm_elevation, 1
                ),

                "wrist_elevation": round(
                    wrist_elevation, 1
                ),

                "torso_tilt": round(
                    current_torso_tilt, 1
                ),

                "extension_status": extension_status,

                "overhead_valid": overhead_valid,
            },
            issues=issues,
        )

        if result.stage == "waiting":

            self._torso_baseline = None

        if (
            result.stage == "start"
            and elbow_angle <= self.DOWN_THRESHOLD
            and self._torso_baseline is None
        ):

            self._torso_baseline = current_torso_tilt

        torso_change = None
        torso_status = "CALIBRATING"

        if self._torso_baseline is not None:

            torso_change = angular_difference(
                current_torso_tilt,
                self._torso_baseline,
            )

            if torso_change > self.TORSO_TILT_THRESHOLD:

                torso_status = "TILT_CHANGED"

                result.issues.append(
                    "TORSO_TILT_CHANGE"
                )

            else:

                torso_status = "STABLE"

        result.metrics.update({
            "torso_status": torso_status,

            "torso_tilt_change": (
                round(torso_change, 1)
                if torso_change is not None
                else None
            ),
        })

        return result
