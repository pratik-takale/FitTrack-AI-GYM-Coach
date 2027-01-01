
import pytest

from app.detectors.registry import (
    create_detector,
    get_supported_exercises,
    UnsupportedExerciseError,
)

from app.detectors.squat import SquatDetector
from app.detectors.pushup import PushUpDetector
from app.detectors.biceps_curl import BicepsCurlDetector
from app.detectors.shoulder_press import ShoulderPressDetector
from app.detectors.lunges import LungesDetector

from app.services.detection_engine import (
    DetectionEngine,
    OutOfOrderFrameError,
)

from app.schemas.pose import PoseFrame, PoseLandmark


def make_frame(timestamp: int):

    return PoseFrame(
        landmarks=[
            PoseLandmark(
                x=0.5,
                y=0.5,
                visibility=0.0,
            )
            for _ in range(33)
        ],
        frame_width=1280,
        frame_height=720,
        timestamp_ms=timestamp,
    )


@pytest.mark.parametrize(
    "slug,expected_class",
    [
        ("squat", SquatDetector),
        ("pushup", PushUpDetector),
        ("biceps_curl", BicepsCurlDetector),
        ("shoulder_press", ShoulderPressDetector),
        ("lunges", LungesDetector),
    ],
)
def test_detector_factory(
    slug,
    expected_class,
):

    detector = create_detector(slug)

    assert isinstance(detector, expected_class)


def test_unsupported_exercise():

    with pytest.raises(UnsupportedExerciseError):

        create_detector("unknown")


def test_supported_exercises():

    assert set(get_supported_exercises()) == {
        "squat",
        "pushup",
        "biceps_curl",
        "shoulder_press",
        "lunges",
    }


def test_independent_detector_instances():

    first = create_detector("squat")
    second = create_detector("squat")

    assert first is not second
    assert first.counter is not second.counter

    first.counter.reps = 5

    assert second.reps == 0


def test_engine_process():

    engine = DetectionEngine("squat")

    result = engine.process(make_frame(100))

    assert result.exercise == "squat"
    assert result.reps == 0
    assert result.pose_valid is False


def test_engine_duplicate_frame():

    engine = DetectionEngine("squat")

    engine.process(make_frame(100))

    with pytest.raises(OutOfOrderFrameError):

        engine.process(make_frame(100))


def test_engine_outdated_frame():

    engine = DetectionEngine("squat")

    engine.process(make_frame(200))

    with pytest.raises(OutOfOrderFrameError):

        engine.process(make_frame(100))


def test_engine_switch_exercise():

    engine = DetectionEngine("squat")

    engine.switch_exercise("pushup")

    assert engine.exercise == "pushup"
    assert engine.reps == 0
    assert engine.stage == "waiting"


def test_engine_reset():

    engine = DetectionEngine("squat")

    engine.process(make_frame(100))

    engine.reset()

    assert engine.reps == 0
    assert engine.stage == "waiting"

    # A fresh timestamp sequence is accepted.
    result = engine.process(make_frame(0))

    assert result.reps == 0


def test_engine_state():

    engine = DetectionEngine("biceps_curl")

    assert engine.get_state() == {
        "exercise": "biceps_curl",
        "reps": 0,
        "stage": "waiting",
    }
