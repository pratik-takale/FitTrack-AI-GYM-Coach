
from app.detectors.squat import SquatDetector
from app.schemas.pose import PoseFrame, PoseLandmark


def make_frame(
    timestamp: int,
    down: bool = False,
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

    landmarks[11] = PoseLandmark(
        x=0.3 if down else 0.5,
        y=0.1,
        visibility=visibility,
    )

    landmarks[23] = PoseLandmark(
        x=0.3 if down else 0.5,
        y=0.5 if down else 0.3,
        visibility=visibility,
    )

    landmarks[25] = PoseLandmark(
        x=0.5,
        y=0.5,
        visibility=visibility,
    )

    landmarks[27] = PoseLandmark(
        x=0.5,
        y=0.7,
        visibility=visibility,
    )

    return PoseFrame(
        landmarks=landmarks,
        frame_width=1000,
        frame_height=1000,
        timestamp_ms=timestamp,
    )


def test_squat_standing_position():

    detector = SquatDetector()

    result = detector.process(make_frame(0))

    assert result.pose_valid is True
    assert result.metrics["knee_angle"] == 180.0
    assert result.metrics["depth_status"] == "STANDING"


def test_complete_squat():

    detector = SquatDetector()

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


def test_squat_low_visibility():

    detector = SquatDetector()

    result = detector.process(
        make_frame(0, visible=False)
    )

    assert result.pose_valid is False
    assert result.reps == 0
    assert "LOW_LANDMARK_CONFIDENCE" in result.issues


def test_squat_reset():

    detector = SquatDetector()

    detector.process(make_frame(0))

    detector.reset()

    assert detector.reps == 0
    assert detector.stage == "waiting"
    assert detector.side_selector.side is None
