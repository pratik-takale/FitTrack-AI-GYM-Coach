
from app.detectors.base_exercise import BaseExercise
from app.detectors.rep_counter import create_rep_counter
from app.core.exercise_config import get_exercise_config
from app.detectors.side_selector import StableSideSelector
from app.detectors.landmarks import LandmarkIndex as LM
from app.detectors.geometry import joint_angle

from app.schemas.pose import PoseFrame
from app.schemas.detection import DetectionResult


class SquatDetector(BaseExercise):

    exercise_slug = "squat"

    CONFIG = get_exercise_config(exercise_slug)

    DOWN_THRESHOLD = CONFIG.lower_threshold
    UP_THRESHOLD = CONFIG.upper_threshold

    MIN_VISIBILITY = CONFIG.min_visibility

    def __init__(self):

        super().__init__(
    counter=create_rep_counter(self.CONFIG)
)
        self.side_selector = StableSideSelector(
            left_indices=(
                LM.LEFT_HIP,
                LM.LEFT_KNEE,
                LM.LEFT_ANKLE,
            ),
            right_indices=(
                LM.RIGHT_HIP,
                LM.RIGHT_KNEE,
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
            hip = LM.LEFT_HIP
            knee = LM.LEFT_KNEE
            ankle = LM.LEFT_ANKLE

        else:

            shoulder = LM.RIGHT_SHOULDER
            hip = LM.RIGHT_HIP
            knee = LM.RIGHT_KNEE
            ankle = LM.RIGHT_ANKLE

        knee_angle = joint_angle(
            frame,
            hip,
            knee,
            ankle,
            self.MIN_VISIBILITY,
        )

        hip_angle = joint_angle(
            frame,
            shoulder,
            hip,
            knee,
            self.MIN_VISIBILITY,
        )

        issues = []

        if knee_angle is None:

            depth_status = "UNKNOWN"
            issues.append("INVALID_JOINT_GEOMETRY")

        elif knee_angle <= self.DOWN_THRESHOLD:

            depth_status = "THRESHOLD_REACHED"

        elif knee_angle >= self.UP_THRESHOLD:

            depth_status = "STANDING"

        else:

            depth_status = "TRANSITION"

        return self.build_result(
            frame=frame,
            angle=knee_angle,
            metrics={
                "side": side,

                "knee_angle": (
                    round(knee_angle, 1)
                    if knee_angle is not None
                    else None
                ),

                "hip_angle": (
                    round(hip_angle, 1)
                    if hip_angle is not None
                    else None
                ),

                "depth_status": depth_status,
            },
            issues=issues,
        )
