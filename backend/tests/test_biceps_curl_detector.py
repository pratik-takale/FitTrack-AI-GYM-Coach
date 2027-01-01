
from app.detectors.biceps_curl import BicepsCurlDetector
from app.schemas.pose import PoseFrame, PoseLandmark


def make_frame(
    timestamp: int,
    curled: bool = False,
    shoulder_x: float = 0.5,
    elbow_x: float = 0.5,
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
        11: (shoulder_x, 0.2),

        13: (elbow_x, 0.4),

        15: (
            elbow_x + 0.05,
            0.25,
        ) if curled else (
            elbow_x,
            0.6,
        ),

        23: (0.5, 0.6),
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


def test_biceps_curl_start():

    detector = BicepsCurlDetector()

    result = detector.process(make_frame(0))

    assert result.pose_valid is True
    assert result.metrics["elbow_angle"] == 180.0


def test_complete_biceps_curl():

    detector = BicepsCurlDetector()

    for timestamp in [0, 50, 100]:
        detector.process(make_frame(timestamp))

    for timestamp in [200, 250, 300]:

        detector.process(
            make_frame(timestamp, curled=True)
        )

    for timestamp in [600, 650, 700]:

        result = detector.process(
            make_frame(timestamp)
        )

    assert result.reps == 1
    assert result.rep_completed is True


def test_elbow_drift():

    detector = BicepsCurlDetector()

    for timestamp in [0, 50, 100]:
        detector.process(make_frame(timestamp))

    result = detector.process(
        make_frame(200, elbow_x=0.65)
    )

    assert "UPPER_ARM_DRIFT" in result.issues


def test_torso_tilt_change():

    detector = BicepsCurlDetector()

    for timestamp in [0, 50, 100]:
        detector.process(make_frame(timestamp))

    result = detector.process(
        make_frame(
            200,
            shoulder_x=0.65,
            elbow_x=0.65,
        )
    )

    assert "TORSO_TILT_CHANGE" in result.issues


def test_biceps_low_visibility():

    detector = BicepsCurlDetector()

    result = detector.process(
        make_frame(0, visible=False)
    )

    assert result.pose_valid is False
    assert result.reps == 0


def test_biceps_reset():

    detector = BicepsCurlDetector()

    for timestamp in [0, 50, 100]:
        detector.process(make_frame(timestamp))

    detector.reset()

    assert detector.reps == 0
    assert detector.stage == "waiting"
    assert detector._arm_baseline is None
    assert detector._torso_baseline is None
