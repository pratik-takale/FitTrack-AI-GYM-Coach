
import pytest

from app.services.detection_engine import (
    DetectionEngine,
    OutOfOrderFrameError,
)

from app.schemas.pose import PoseFrame, PoseLandmark


def make_frame(
    timestamp: int,
    down: bool = False,
    width: int = 1000,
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

        11: (0.5, 0.1),

        23: (
            (0.3, 0.5)
            if down
            else (0.5, 0.3)
        ),

        25: (0.5, 0.5),

        27: (0.5, 0.7),
    }

    for index, (x, y) in points.items():

        landmarks[index] = PoseLandmark(
            x=x,
            y=y,
            visibility=visibility,
        )

    return PoseFrame(
        landmarks=landmarks,
        frame_width=width,
        frame_height=1000,
        timestamp_ms=timestamp,
    )


def make_engine():

    return DetectionEngine(
        "squat",
        smoothing_enabled=False,
    )


def prepare_active_movement(engine):

    for timestamp in [0, 50, 100]:

        engine.process(make_frame(timestamp))

    for timestamp in [200, 250, 300]:

        engine.process(
            make_frame(timestamp, down=True)
        )


def test_missing_pose_response():

    engine = make_engine()

    result = engine.process_missing_pose(100)

    assert result.pose_detected is False
    assert result.pose_valid is False
    assert result.tracking_status == "no_pose"

    assert result.metrics == {}

    assert "NO_POSE_DETECTED" in result.issues


def test_missing_pose_preserves_completed_reps():

    engine = make_engine()

    prepare_active_movement(engine)

    for timestamp in [600, 650, 700]:

        engine.process(make_frame(timestamp))

    assert engine.reps == 1

    result = engine.process_missing_pose(800)

    assert result.reps == 1
    assert result.stage == "waiting"


def test_interrupted_rep_not_counted():

    engine = make_engine()

    prepare_active_movement(engine)

    assert engine.stage == "active"

    engine.process_missing_pose(400)

    for timestamp in [600, 650, 700]:

        result = engine.process(
            make_frame(timestamp)
        )

    assert result.reps == 0
    assert result.tracking_status == "tracking"


def test_frame_gap_recovery():

    engine = make_engine()

    prepare_active_movement(engine)

    result = engine.process(
        make_frame(1000)
    )

    assert result.reps == 0
    assert result.stage == "waiting"
    assert result.tracking_status == "recovering"


def test_resolution_change_recovery():

    engine = make_engine()

    prepare_active_movement(engine)

    result = engine.process(
        make_frame(400, width=1200)
    )

    assert result.reps == 0
    assert result.stage == "waiting"
    assert result.tracking_status == "recovering"


def test_low_confidence_tracking():

    engine = make_engine()

    result = engine.process(
        make_frame(0, visible=False)
    )

    assert result.pose_detected is True
    assert result.pose_valid is False
    assert result.tracking_status == "low_confidence"


def test_missing_pose_duplicate_timestamp():

    engine = make_engine()

    engine.process_missing_pose(100)

    with pytest.raises(OutOfOrderFrameError):

        engine.process_missing_pose(100)
