
from app.detectors.shoulder_press import ShoulderPressDetector
from app.schemas.pose import PoseFrame, PoseLandmark


def make_frame(
    timestamp: int,
    pressed: bool = False,
    horizontal: bool = False,
    visible: bool = True,
    hip_x: float = 0.5,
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

    if pressed:

        elbow = (0.5, 0.22)
        wrist = (0.5, 0.06)

    elif horizontal:

        elbow = (0.65, 0.4)
        wrist = (0.8, 0.4)

    else:

        elbow = (0.3, 0.4)
        wrist = (0.3, 0.2)

    points = {
        11: (0.5, 0.4),
        13: elbow,
        15: wrist,
        23: (hip_x, 0.7),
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


def test_shoulder_press_start():

    detector = ShoulderPressDetector()

    result = detector.process(make_frame(0))

    assert result.pose_valid is True
    assert result.metrics["elbow_angle"] == 90.0

    assert (
        result.metrics["extension_status"]
        == "START_POSITION"
    )


def test_complete_shoulder_press():

    detector = ShoulderPressDetector()

    for timestamp in [0, 50, 100]:
        detector.process(make_frame(timestamp))

    for timestamp in [200, 250, 300]:

        detector.process(
            make_frame(timestamp, pressed=True)
        )

    for timestamp in [600, 650, 700]:

        result = detector.process(
            make_frame(timestamp)
        )

    assert result.reps == 1
    assert result.rep_completed is True


def test_extension_without_overhead():

    detector = ShoulderPressDetector()

    result = detector.process(
        make_frame(0, horizontal=True)
    )

    assert result.pose_valid is False
    assert result.reps == 0
    assert "EXTENSION_NOT_OVERHEAD" in result.issues


def test_shoulder_press_torso_change():

    detector = ShoulderPressDetector()

    for timestamp in [0, 50, 100]:
        detector.process(make_frame(timestamp))

    result = detector.process(
        make_frame(200, hip_x=0.65)
    )

    assert "TORSO_TILT_CHANGE" in result.issues


def test_shoulder_press_low_visibility():

    detector = ShoulderPressDetector()

    result = detector.process(
        make_frame(0, visible=False)
    )

    assert result.pose_valid is False
    assert result.reps == 0


def test_shoulder_press_reset():

    detector = ShoulderPressDetector()

    for timestamp in [0, 50, 100]:
        detector.process(make_frame(timestamp))

    detector.reset()

    assert detector.reps == 0
    assert detector.stage == "waiting"
    assert detector._torso_baseline is None
