
from app.detectors.base_exercise import BaseExercise
from app.detectors.rep_counter import create_rep_counter
from app.core.exercise_config import get_exercise_config
from app.detectors.side_selector import StableSideSelector
from app.detectors.landmarks import LandmarkIndex as LM

from app.detectors.geometry import (
    joint_angle,
    get_point,
    hip_deviation_ratio,
)

from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult


class PushUpDetector(BaseExercise):

    exercise_slug = "pushup"

    CONFIG = get_exercise_config(exercise_slug)

    DOWN_THRESHOLD = CONFIG.lower_threshold
    UP_THRESHOLD = CONFIG.upper_threshold

    MIN_VISIBILITY = CONFIG.min_visibility

    HIP_DEVIATION_TOLERANCE = (
    CONFIG.hip_deviation_tolerance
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
                LM.LEFT_ANKLE,
            ),
            right_indices=(
                LM.RIGHT_SHOULDER,
                LM.RIGHT_ELBOW,
                LM.RIGHT_WRIST,
                LM.RIGHT_HIP,
                LM.RIGHT_ANKLE,
            ),
            min_visibility=self.MIN_VISIBILITY,
        )

    def reset(self) -> None:

        super().reset()
        self.side_selector.reset()

    def process(
        self,
        frame: PoseFrame,
    ) -> DetectionResult:

        side = self.side_selector.select(frame)

        if side is None:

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
            ankle = LM.LEFT_ANKLE

        else:

            shoulder = LM.RIGHT_SHOULDER
            elbow = LM.RIGHT_ELBOW
            wrist = LM.RIGHT_WRIST
            hip = LM.RIGHT_HIP
            ankle = LM.RIGHT_ANKLE

        elbow_angle = joint_angle(
            frame,
            shoulder,
            elbow,
            wrist,
            self.MIN_VISIBILITY,
        )

        body_angle = joint_angle(
            frame,
            shoulder,
            hip,
            ankle,
            self.MIN_VISIBILITY,
        )

        deviation = hip_deviation_ratio(
            get_point(frame, shoulder),
            get_point(frame, hip),
            get_point(frame, ankle),
        )

        issues = []
        counting_angle = elbow_angle

        if elbow_angle is None:

            issues.append("INVALID_JOINT_GEOMETRY")

        if deviation is None or body_angle is None:

            body_alignment = "UNKNOWN"
            hip_status = "UNKNOWN"

            counting_angle = None

            issues.append("UNSUITABLE_BODY_PROJECTION")

        else:

            if body_angle >= self.CONFIG.body_straight_threshold:
                body_alignment = "STRAIGHT"

            elif body_angle >= self.CONFIG.body_bend_threshold:
                body_alignment = "BENT"

            else:
                body_alignment = "LARGE_BEND"

            if deviation > self.HIP_DEVIATION_TOLERANCE:

                hip_status = "SAGGING"
                issues.append("HIP_BELOW_BODY_LINE")

            elif deviation < -self.HIP_DEVIATION_TOLERANCE:

                hip_status = "PIKED_UP"
                issues.append("HIP_ABOVE_BODY_LINE")

            else:

                hip_status = "LEVEL"

        return self.build_result(
            frame=frame,
            angle=counting_angle,
            metrics={
                "side": side,

                "elbow_angle": (
                    round(elbow_angle, 1)
                    if elbow_angle is not None
                    else None
                ),

                "body_angle": (
                    round(body_angle, 1)
                    if body_angle is not None
                    else None
                ),

                "hip_deviation": (
                    round(deviation, 4)
                    if deviation is not None
                    else None
                ),

                "body_alignment": body_alignment,

                "hip_status": hip_status,
            },
            issues=issues,
        )
