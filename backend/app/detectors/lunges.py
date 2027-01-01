
import math

from app.detectors.base_exercise import BaseExercise
from app.detectors.rep_counter import create_rep_counter
from app.core.exercise_config import get_exercise_config
from app.detectors.landmarks import LandmarkIndex as LM

from app.detectors.geometry import (
    joint_angle,
    get_point,
    landmarks_visible,
    torso_tilt,
    angular_difference,
)

from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult


class LungesDetector(BaseExercise):

    exercise_slug = "lunges"

    CONFIG = get_exercise_config(exercise_slug)

    DOWN_THRESHOLD = CONFIG.lower_threshold
    UP_THRESHOLD = CONFIG.upper_threshold

    MIN_VISIBILITY = CONFIG.min_visibility

    MIN_STANCE_RATIO = CONFIG.min_stance_ratio

    TORSO_TILT_THRESHOLD = CONFIG.torso_tilt_threshold

    def __init__(self):

        super().__init__(
    counter=create_rep_counter(self.CONFIG)
)

        self._working_leg = None
        self._torso_baseline = None

    def _reset_tracking(self):

        self._working_leg = None
        self._torso_baseline = None

    def reset(self) -> None:

        super().reset()
        self._reset_tracking()

    def _stance_ratio(
        self,
        frame: PoseFrame,
    ) -> float | None:

        left_hip = get_point(frame, LM.LEFT_HIP)
        left_knee = get_point(frame, LM.LEFT_KNEE)
        left_ankle = get_point(frame, LM.LEFT_ANKLE)

        right_hip = get_point(frame, LM.RIGHT_HIP)
        right_knee = get_point(frame, LM.RIGHT_KNEE)
        right_ankle = get_point(frame, LM.RIGHT_ANKLE)

        left_leg_length = (
            math.dist(left_hip, left_knee)
            + math.dist(left_knee, left_ankle)
        )

        right_leg_length = (
            math.dist(right_hip, right_knee)
            + math.dist(right_knee, right_ankle)
        )

        average_leg_length = (
            left_leg_length + right_leg_length
        ) / 2

        if average_leg_length < 1e-8:
            return None

        ankle_separation = abs(
            left_ankle[0] - right_ankle[0]
        )

        return ankle_separation / average_leg_length

    def _torso_tilt(
        self,
        frame: PoseFrame,
    ) -> float | None:

        if not landmarks_visible(
            frame,
            LM.LEFT_SHOULDER,
            LM.RIGHT_SHOULDER,
            LM.LEFT_HIP,
            LM.RIGHT_HIP,
            min_visibility=self.MIN_VISIBILITY,
        ):
            return None

        ls = get_point(frame, LM.LEFT_SHOULDER)
        rs = get_point(frame, LM.RIGHT_SHOULDER)

        lh = get_point(frame, LM.LEFT_HIP)
        rh = get_point(frame, LM.RIGHT_HIP)

        shoulder_mid = (
            (ls[0] + rs[0]) / 2,
            (ls[1] + rs[1]) / 2,
        )

        hip_mid = (
            (lh[0] + rh[0]) / 2,
            (lh[1] + rh[1]) / 2,
        )

        return torso_tilt(
            shoulder_mid,
            hip_mid,
        )

    def process(
        self,
        frame: PoseFrame,
    ) -> DetectionResult:

        left_angle = joint_angle(
            frame,
            LM.LEFT_HIP,
            LM.LEFT_KNEE,
            LM.LEFT_ANKLE,
            self.MIN_VISIBILITY,
        )

        right_angle = joint_angle(
            frame,
            LM.RIGHT_HIP,
            LM.RIGHT_KNEE,
            LM.RIGHT_ANKLE,
            self.MIN_VISIBILITY,
        )

        if left_angle is None or right_angle is None:

            self._reset_tracking()

            return self.build_result(
                frame=frame,
                angle=None,
                issues=["INVALID_LOWER_BODY_POSE"],
            )

        stance_ratio = self._stance_ratio(frame)

        knee_angle = min(
            left_angle,
            right_angle,
        )

        current_torso_tilt = self._torso_tilt(frame)

        issues = []

        counting_angle = knee_angle

        if stance_ratio is None:

            counting_angle = None

            depth_status = "UNKNOWN"

            issues.append("INVALID_STANCE_GEOMETRY")

        elif knee_angle <= self.DOWN_THRESHOLD:

            if stance_ratio >= self.MIN_STANCE_RATIO:

                depth_status = "THRESHOLD_REACHED"

            else:

                counting_angle = None

                depth_status = "INSUFFICIENT_SPLIT"

                issues.append(
                    "INSUFFICIENT_SPLIT_STANCE"
                )

        elif knee_angle >= self.UP_THRESHOLD:

            depth_status = "STANDING"

        else:

            depth_status = "TRANSITION"

        previous_stage = self.stage

        result = self.build_result(
            frame=frame,
            angle=counting_angle,
            metrics={
                "left_knee_angle": round(left_angle, 1),

                "right_knee_angle": round(right_angle, 1),

                "knee_angle": round(knee_angle, 1),

                "stance_ratio": (
                    round(stance_ratio, 3)
                    if stance_ratio is not None
                    else None
                ),

                "depth_status": depth_status,

                "torso_tilt": (
                    round(current_torso_tilt, 1)
                    if current_torso_tilt is not None
                    else None
                ),
            },
            issues=issues,
        )

        if result.stage == "waiting":

            self._reset_tracking()

        # Identify the more-flexed leg once the
        # active phase has been confirmed.
        if (
            previous_stage != "active"
            and result.stage == "active"
        ):

            if (
    abs(left_angle - right_angle)
    < self.CONFIG.min_leg_angle_difference
):

                self._working_leg = "undetermined"

            elif left_angle < right_angle:

                self._working_leg = "left"

            else:

                self._working_leg = "right"

        # Capture the initial torso position.
        if (
            result.stage == "start"
            and knee_angle >= self.UP_THRESHOLD
            and self._torso_baseline is None
            and current_torso_tilt is not None
        ):

            self._torso_baseline = current_torso_tilt

        torso_change = None
        torso_status = "UNKNOWN"

        if (
            self._torso_baseline is not None
            and current_torso_tilt is not None
        ):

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
            "working_leg": self._working_leg,

            "torso_status": torso_status,

            "torso_tilt_change": (
                round(torso_change, 1)
                if torso_change is not None
                else None
            ),
        })

        # Preserve the leg label in the completed
        # repetition result, then clear it.
        if result.stage == "start":

            self._working_leg = None

        return result
