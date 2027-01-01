
from app.detectors.lunges import LungesDetector
from app.schemas.pose import PoseFrame, PoseLandmark


def make_frame(
    timestamp: int,
    down: bool = False,
    narrow: bool = False,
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

    if down:

        points = {
            11: (0.3, 0.2),
            12: (0.3, 0.1),

            23: (0.3, 0.5),
            25: (0.5, 0.5),
            27: (0.5, 0.7),

            24: (0.3, 0.3),
            26: (0.3, 0.5),

            28: (
                (0.51, 0.7)
                if narrow
                else (0.2, 0.7)
            ),
        }

    else:

        points = {
            11: (0.45, 0.1),
            12: (0.55, 0.1),

            23: (0.45, 0.3),
            25: (0.45, 0.5),
            27: (0.45, 0.7),

            24: (0.55, 0.3),
            26: (0.55, 0.5),
            28: (0.55, 0.7),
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


def test_lunges_start():

    detector = LungesDetector()

    result = detector.process(make_frame(0))

    assert result.pose_valid is True
    assert result.metrics["left_knee_angle"] == 180.0
    assert result.metrics["right_knee_angle"] == 180.0
    assert result.metrics["depth_status"] == "STANDING"


def test_complete_lunge():

    detector = LungesDetector()

    for timestamp in [0, 50, 100]:

        detector.process(make_frame(timestamp))

    for timestamp in [200, 250, 300]:

        result = detector.process(
            make_frame(timestamp, down=True)
        )

    assert result.stage == "active"

    for timestamp in [600, 650, 700]:

        result = detector.process(
            make_frame(timestamp)
        )

    assert result.reps == 1
    assert result.rep_completed is True


def test_insufficient_split_stance():

    detector = LungesDetector()

    result = detector.process(
        make_frame(
            0,
            down=True,
            narrow=True,
        )
    )

    assert result.pose_valid is False

    assert (
        "INSUFFICIENT_SPLIT_STANCE"
        in result.issues
    )


def test_working_leg_detection():

    detector = LungesDetector()

    for timestamp in [0, 50, 100]:

        detector.process(make_frame(timestamp))

    for timestamp in [200, 250, 300]:

        result = detector.process(
            make_frame(timestamp, down=True)
        )

    assert result.metrics["working_leg"] == "left"


def test_lunges_low_visibility():

    detector = LungesDetector()

    result = detector.process(
        make_frame(0, visible=False)
    )

    assert result.pose_valid is False
    assert result.reps == 0


def test_lunges_reset():

    detector = LungesDetector()

    detector.process(make_frame(0))

    detector.reset()

    assert detector.reps == 0
    assert detector.stage == "waiting"

    assert detector._working_leg is None
    assert detector._torso_baseline is None
