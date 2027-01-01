
from types import MappingProxyType

from app.detectors.base_exercise import BaseExercise

from app.detectors.squat import SquatDetector
from app.detectors.pushup import PushUpDetector
from app.detectors.biceps_curl import BicepsCurlDetector
from app.detectors.shoulder_press import ShoulderPressDetector
from app.detectors.lunges import LungesDetector
from app.core.exceptions import UnsupportedExerciseError



DETECTOR_REGISTRY = MappingProxyType({
    "squat": SquatDetector,
    "pushup": PushUpDetector,
    "biceps_curl": BicepsCurlDetector,
    "shoulder_press": ShoulderPressDetector,
    "lunges": LungesDetector,
})


def create_detector(exercise_slug: str) -> BaseExercise:

    detector_class = DETECTOR_REGISTRY.get(exercise_slug)

    if detector_class is None:

        raise UnsupportedExerciseError(
            f"Unsupported exercise: {exercise_slug}"
        )

    return detector_class()


def get_supported_exercises() -> list[str]:

    return list(DETECTOR_REGISTRY.keys())


def is_exercise_supported(exercise_slug: str) -> bool:

    return exercise_slug in DETECTOR_REGISTRY
