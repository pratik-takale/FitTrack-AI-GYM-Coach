
from app.detectors.landmarks import LandmarkIndex as LM

from app.schemas.pose import PoseFrame
from app.schemas.detection import LandmarkConfidence
from app.core.exercise_config import (
    processing_config,
    get_exercise_config,
)

REQUIRED_LANDMARKS = {

    "squat": {

        "left": (
            LM.LEFT_HIP,
            LM.LEFT_KNEE,
            LM.LEFT_ANKLE,
        ),

        "right": (
            LM.RIGHT_HIP,
            LM.RIGHT_KNEE,
            LM.RIGHT_ANKLE,
        ),
    },

    "pushup": {

        "left": (
            LM.LEFT_SHOULDER,
            LM.LEFT_ELBOW,
            LM.LEFT_WRIST,
            LM.LEFT_HIP,
            LM.LEFT_ANKLE,
        ),

        "right": (
            LM.RIGHT_SHOULDER,
            LM.RIGHT_ELBOW,
            LM.RIGHT_WRIST,
            LM.RIGHT_HIP,
            LM.RIGHT_ANKLE,
        ),
    },

    "biceps_curl": {

        "left": (
            LM.LEFT_SHOULDER,
            LM.LEFT_ELBOW,
            LM.LEFT_WRIST,
            LM.LEFT_HIP,
        ),

        "right": (
            LM.RIGHT_SHOULDER,
            LM.RIGHT_ELBOW,
            LM.RIGHT_WRIST,
            LM.RIGHT_HIP,
        ),
    },

    "shoulder_press": {

        "left": (
            LM.LEFT_SHOULDER,
            LM.LEFT_ELBOW,
            LM.LEFT_WRIST,
            LM.LEFT_HIP,
        ),

        "right": (
            LM.RIGHT_SHOULDER,
            LM.RIGHT_ELBOW,
            LM.RIGHT_WRIST,
            LM.RIGHT_HIP,
        ),
    },

    "lunges": {

        "both": (
            LM.LEFT_HIP,
            LM.LEFT_KNEE,
            LM.LEFT_ANKLE,
            LM.RIGHT_HIP,
            LM.RIGHT_KNEE,
            LM.RIGHT_ANKLE,
        ),
    },
}


def landmark_score(
    frame: PoseFrame,
    index: int,
) -> float:

    landmark = frame.landmarks[index]

    if not (
        0 <= landmark.x <= 1
        and 0 <= landmark.y <= 1
    ):
        return 0.0

    if landmark.presence is not None:

        return min(
            landmark.visibility,
            landmark.presence,
        )

    return landmark.visibility


def evaluate_group(
    frame: PoseFrame,
    indices: tuple[int, ...],
    side: str,
    min_visibility: float = processing_config.min_visibility,
) -> LandmarkConfidence:

    scores = [
        landmark_score(frame, index)
        for index in indices
    ]

    score = min(scores)

    visible_count = sum(
        value >= min_visibility
        for value in scores
    )

    if score < min_visibility:

        level = "low"

    elif score >= processing_config.high_confidence:

        level = "high"

    else:

        level = "medium"

    return LandmarkConfidence(
        score=score,
        level=level,
        required_count=len(indices),
        visible_count=visible_count,
        evaluated_side=side,
    )

def calculate_confidence(
    frame: PoseFrame,
    exercise_slug: str,
    selected_side: str | None = None,
) -> LandmarkConfidence:

    groups = REQUIRED_LANDMARKS.get(exercise_slug)

    if groups is None:

        raise ValueError(
            f"Unknown exercise: {exercise_slug}"
        )

    config = get_exercise_config(exercise_slug)

    if selected_side in groups:

        return evaluate_group(
            frame,
            groups[selected_side],
            selected_side,
            config.min_visibility,
        )

    results = [
        evaluate_group(
            frame,
            indices,
            side,
            config.min_visibility,
        )

        for side, indices in groups.items()
    ]

    return max(
        results,
        key=lambda result: result.score,
    )


