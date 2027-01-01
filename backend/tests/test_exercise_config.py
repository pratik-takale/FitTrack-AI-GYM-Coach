
import pytest

from pydantic import ValidationError

from app.core.exercise_config import (
    ExerciseConfig,
    get_exercise_config,
)

from app.detectors.registry import (
    create_detector,
    get_supported_exercises,
)


@pytest.mark.parametrize(
    "slug,lower,upper,start_high",
    [
        ("squat", 100, 160, True),
        ("pushup", 90, 160, True),
        ("biceps_curl", 50, 160, True),
        ("shoulder_press", 90, 160, False),
        ("lunges", 100, 160, True),
    ],
)
def test_detector_configuration(
    slug,
    lower,
    upper,
    start_high,
):

    detector = create_detector(slug)

    assert detector.counter.lower_threshold == lower

    assert detector.counter.upper_threshold == upper

    assert detector.counter.start_is_high == start_high


def test_invalid_thresholds():

    with pytest.raises(ValidationError):

        ExerciseConfig(
            lower_threshold=170,
            upper_threshold=90,
        )


def test_unsupported_configuration():

    with pytest.raises(ValueError):

        get_exercise_config("unknown")


def test_all_detectors_have_configuration():

    for slug in get_supported_exercises():

        assert get_exercise_config(slug) is not None


def test_configuration_is_immutable():

    config = get_exercise_config("squat")

    with pytest.raises(ValidationError):

        config.lower_threshold = 80
