
from app.processing.confidence import calculate_confidence

from app.services.detection_engine import DetectionEngine

from app.schemas.pose import PoseFrame, PoseLandmark


def make_frame(visibility=1.0):

    return PoseFrame(
        landmarks=[
            PoseLandmark(
                x=0.5,
                y=0.5,
                visibility=visibility,
            )
            for _ in range(33)
        ],
        frame_width=1280,
        frame_height=720,
        timestamp_ms=0,
    )


def test_high_confidence():

    frame = make_frame(0.95)

    result = calculate_confidence(
        frame, "squat"
    )

    assert result.level == "high"
    assert result.score == 0.95
    assert result.visible_count == 3


def test_medium_confidence():

    frame = make_frame(0.8)

    result = calculate_confidence(
        frame, "pushup"
    )

    assert result.level == "medium"
    assert result.score == 0.8


def test_best_visible_side():

    frame = make_frame(0.95)

    frame.landmarks[25].visibility = 0.3

    result = calculate_confidence(
        frame, "squat"
    )

    assert result.evaluated_side == "right"
    assert result.score == 0.95


def test_selected_side_confidence():

    frame = make_frame(0.95)

    frame.landmarks[25].visibility = 0.3

    result = calculate_confidence(
        frame,
        "squat",
        selected_side="left",
    )

    assert result.level == "low"
    assert result.score == 0.3
    assert result.visible_count == 2


def test_landmark_presence():

    frame = make_frame(0.95)

    frame.landmarks[15].presence = 0.4

    result = calculate_confidence(
        frame,
        "biceps_curl",
        selected_side="left",
    )

    assert result.score == 0.4
    assert result.level == "low"


def test_outside_frame():

    frame = make_frame()

    frame.landmarks[25].x = 1.2

    result = calculate_confidence(
        frame,
        "squat",
        selected_side="left",
    )

    assert result.score == 0.0


def test_bilateral_lunges_confidence():

    frame = make_frame(0.95)

    frame.landmarks[28].visibility = 0.4

    result = calculate_confidence(
        frame, "lunges"
    )

    assert result.evaluated_side == "both"
    assert result.required_count == 6
    assert result.visible_count == 5
    assert result.level == "low"


def test_engine_confidence_response():

    engine = DetectionEngine("squat")

    result = engine.process(make_frame())

    assert result.landmark_confidence is not None

    assert result.landmark_confidence.level == "high"

    # Confident landmarks can still have invalid geometry.
    assert result.pose_valid is False
