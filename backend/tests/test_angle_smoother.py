
import math
import pytest

from app.processing.angle_smoother import AngleSmoother
from app.services.detection_engine import DetectionEngine

def test_initial_angle():

    smoother = AngleSmoother()

    assert smoother.update(160, 0) == 160

    assert smoother.velocity_deg_s is None

def test_angle_smoothing():

    smoother = AngleSmoother(
        time_constant_ms=100
    )

    smoother.update(160, 0)

    result = smoother.update(100, 100)

    alpha = 1 - math.exp(-1)

    expected = (
        alpha * 100
        + (1 - alpha) * 160
    )

    assert result == pytest.approx(expected)

def test_angular_velocity():

    smoother = AngleSmoother(
        enabled=False
    )

    smoother.update(160, 0)

    result = smoother.update(100, 500)

    assert result == 100

    assert smoother.velocity_deg_s == pytest.approx(
        -120
    )

def test_invalid_angle():

    smoother = AngleSmoother()

    smoother.update(160, 0)

    assert smoother.update(None, 100) is None

    assert smoother.velocity_deg_s is None

    assert smoother.update(100, 200) == 100

def test_angle_frame_gap():

    smoother = AngleSmoother(
        max_frame_gap_ms=500
    )

    smoother.update(160, 0)

    result = smoother.update(90, 1000)

    assert result == 90

    assert smoother.velocity_deg_s is None

def test_outdated_timestamp():

    smoother = AngleSmoother(
        enabled=False
    )

    smoother.update(160, 100)

    assert smoother.update(90, 50) is None

    assert smoother.update(140, 200) == 140

def test_reset():

    smoother = AngleSmoother()

    smoother.update(160, 100)

    smoother.reset()

    assert smoother.update(90, 0) == 90

    assert smoother.velocity_deg_s is None

def test_conflicting_smoothing_modes():

    with pytest.raises(ValueError):

        DetectionEngine(
            "squat",
            smoothing_enabled=True,
            angle_smoothing_enabled=True,
        )