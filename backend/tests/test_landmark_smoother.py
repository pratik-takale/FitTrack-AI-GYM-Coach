
import math
import pytest
from app.processing.landmark_smoother import LandmarkSmoother
from app.schemas.pose import PoseFrame, PoseLandmark


def make_frame(
    timestamp,
    x=0.5,
    visibility=1.0,
    width=1280,
):

    return PoseFrame(
        landmarks=[
            PoseLandmark(
                x=x,
                y=0.5,
                visibility=visibility,
            )
            for _ in range(33)
        ],
        frame_width=width,
        frame_height=720,
        timestamp_ms=timestamp,
    )


def test_initial_frame():

    smoother = LandmarkSmoother()

    result = smoother.process(
        make_frame(0, x=0.4)
    )

    assert result.landmarks[0].x == 0.4


def test_ema_smoothing():

    smoother = LandmarkSmoother(
        time_constant_ms=100
    )

    smoother.process(
        make_frame(0, x=0.4)
    )

    result = smoother.process(
        make_frame(100, x=0.6)
    )

    alpha = 1 - math.exp(-1)

    expected = (
        alpha * 0.6
        + (1 - alpha) * 0.4
    )

    assert result.landmarks[0].x == pytest.approx(
        expected
    )


def test_low_visibility_resets_landmark():

    smoother = LandmarkSmoother()

    smoother.process(make_frame(0, x=0.3))

    result = smoother.process(
        make_frame(
            50,
            x=0.8,
            visibility=0.2,
        )
    )

    assert result.landmarks[0].visibility == 0.2

    recovered = smoother.process(
        make_frame(100, x=0.7)
    )

    assert recovered.landmarks[0].x == 0.7


def test_frame_gap_reset():

    smoother = LandmarkSmoother(
        max_frame_gap_ms=500
    )

    smoother.process(
        make_frame(0, x=0.3)
    )

    result = smoother.process(
        make_frame(1000, x=0.8)
    )

    assert result.landmarks[0].x == 0.8


def test_resolution_change_reset():

    smoother = LandmarkSmoother()

    smoother.process(
        make_frame(0, x=0.3, width=1280)
    )

    result = smoother.process(
        make_frame(50, x=0.8, width=1920)
    )

    assert result.landmarks[0].x == 0.8


def test_duplicate_frame():

    smoother = LandmarkSmoother()

    smoother.process(make_frame(100))

    with pytest.raises(ValueError):

        smoother.process(make_frame(100))


def test_reset():

    smoother = LandmarkSmoother()

    smoother.process(make_frame(100, x=0.2))

    smoother.reset()

    result = smoother.process(
        make_frame(0, x=0.8)
    )

    assert result.landmarks[0].x == 0.8
