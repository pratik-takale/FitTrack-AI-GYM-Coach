
import pytest

from app.detectors.pushup import PushUpDetector
from app.detectors.geometry import hip_deviation_ratio
from app.schemas.pose import PoseFrame, PoseLandmark


def make_frame(
    timestamp: int,
    down: bool = False,
    hip_y: float = 0.4,
    visible: bool = True,
):

    landmarks = [
        PoseLandmark(
            x=0.5,
            y=0.5,
            visibility=0.0,
        )
        for _ in range(33)
    ]

    visibility = 1.0 if visible else 0.2

    points = {
        11: (0.3, 0.4),

        13: (0.2, 0.4) if down else (0.3, 0.5),

        15: (0.2, 0.5) if down else (0.3, 0.6),

        23: (0.55, hip_y),

        27: (0.8, 0.4),
    }

    for index, (x, y) in points.items():

        landmarks[index] = PoseLandmark(
            x=x,
            y=y,
            visibility=visibility,
        )

    return PoseFrame(
        landmarks=landmarks,
        frame_width=1000,
        frame_height=1000,
        timestamp_ms=timestamp,
    )


def test_pushup_start_position():

    detector = PushUpDetector()

    result = detector.process(make_frame(0))

    assert result.pose_valid is True
    assert result.metrics["elbow_angle"] == 180.0
    assert result.metrics["hip_status"] == "LEVEL"


def test_complete_pushup():

    detector = PushUpDetector()

    for timestamp in [0, 50, 100]:
        detector.process(make_frame(timestamp))

    for timestamp in [200, 250, 300]:
        detector.process(
            make_frame(timestamp, down=True)
        )

    for timestamp in [600, 650, 700]:
        result = detector.process(
            make_frame(timestamp)
        )

    assert result.reps == 1
    assert result.rep_completed is True


def test_pushup_hip_sag():

    detector = PushUpDetector()

    result = detector.process(
        make_frame(0, hip_y=0.46)
    )

    assert result.metrics["hip_status"] == "SAGGING"
    assert "HIP_BELOW_BODY_LINE" in result.issues


def test_pushup_low_visibility():

    detector = PushUpDetector()

    result = detector.process(
        make_frame(0, visible=False)
    )

    assert result.pose_valid is False
    assert result.reps == 0


def test_mirrored_hip_deviation():

    left = hip_deviation_ratio(
        (0, 0),
        (5, 1),
        (10, 0),
    )

    right = hip_deviation_ratio(
        (10, 0),
        (5, 1),
        (0, 0),
    )

    assert left == pytest.approx(0.1)
    assert right == pytest.approx(0.1)


def test_vertical_body_projection():

    result = hip_deviation_ratio(
        (0, 0),
        (0, 5),
        (0, 10),
    )

    assert result is None
