
from app.detectors.rep_counter import (
    RepCounter,
    RepStage,
)


def test_complete_repetition():

    counter = RepCounter(100, 160)

    frames = [
        (0, 170),
        (50, 170),
        (100, 170),
        (200, 130),
        (300, 90),
        (350, 90),
        (400, 90),
        (500, 130),
        (650, 170),
        (700, 170),
        (750, 170),
    ]

    for timestamp, angle in frames:
        counter.update(angle, timestamp)

    assert counter.reps == 1
    assert counter.stage == RepStage.START


def test_incomplete_repetition():

    counter = RepCounter(100, 160)

    counter.update(90, 0)
    counter.update(90, 50)
    counter.update(90, 100)

    counter.update(170, 200)
    counter.update(170, 250)
    counter.update(170, 300)

    assert counter.reps == 0


def test_invalid_pose():

    counter = RepCounter(100, 160)

    counter.update(170, 0)
    counter.update(170, 50)
    counter.update(170, 100)

    counter.update(None, 150)

    assert counter.reps == 0
    assert counter.stage == RepStage.WAITING


def test_reset():

    counter = RepCounter(100, 160)

    counter.update(170, 0)
    counter.update(170, 50)
    counter.update(170, 100)

    counter.reset()

    assert counter.reps == 0
    assert counter.stage == RepStage.WAITING
