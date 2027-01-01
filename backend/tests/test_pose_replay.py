
import pytest

from pydantic import ValidationError

from app.schemas.replay import PoseSequence

from app.services.pose_replay_service import run_replay

from scripts.generate_sample_pose import build_sample


@pytest.mark.parametrize(
    "mode",
    [
        "raw",
        "landmark",
        "angle",
    ],
)
def test_pose_sequence_replay(mode):

    sequence = build_sample()

    result = run_replay(sequence, mode)

    assert result.expected_reps == 2
    assert result.predicted_reps == 2
    assert result.absolute_error == 0
    assert result.exact_match is True


def test_missing_pose_in_replay():

    sequence = build_sample()

    result = run_replay(sequence, "raw")

    assert result.missing_frames == 1
    assert result.total_frames == 65


def test_benchmark_metrics():

    sequence = build_sample()

    result = run_replay(sequence, "landmark")

    assert result.mean_latency_ms >= 0
    assert result.p95_latency_ms >= 0
    assert result.processing_fps > 0

    assert 0 <= result.valid_frame_ratio <= 1


def test_repetition_count_error():

    sequence = build_sample().model_copy(
        update={"expected_reps": 3}
    )

    result = run_replay(sequence, "raw")

    assert result.absolute_error == 1
    assert result.exact_match is False


def test_invalid_timestamp_order():

    sequence = build_sample()

    with pytest.raises(ValidationError):

        PoseSequence(
            name="invalid_sequence",
            exercise_slug="squat",
            expected_reps=0,
            frames=[
                sequence.frames[1],
                sequence.frames[0],
            ],
        )
