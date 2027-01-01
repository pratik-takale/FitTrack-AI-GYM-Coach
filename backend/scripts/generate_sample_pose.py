
from pathlib import Path

from app.schemas.pose import (
    PoseFrame,
    PoseLandmark,
)

from app.schemas.replay import (
    PoseSequence,
    MissingPoseFrame,
)


def make_pose(
    timestamp: int,
    down: bool,
) -> PoseFrame:

    landmarks = [
        PoseLandmark(
            x=0.5,
            y=0.5,
            visibility=0.0,
        )
        for _ in range(33)
    ]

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
            visibility=1.0,
        )

    return PoseFrame(
        landmarks=landmarks,
        frame_width=1000,
        frame_height=1000,
        timestamp_ms=timestamp,
    )


def build_sample() -> PoseSequence:

    frames = []

    timestamp = 0

    def add_frames(down, count):

        nonlocal timestamp

        for _ in range(count):

            frames.append(
                make_pose(timestamp, down)
            )

            timestamp += 50

    # First repetition
    add_frames(False, 8)
    add_frames(True, 12)
    add_frames(False, 12)

    # Temporary tracking interruption
    frames.append(
        MissingPoseFrame(
            pose_detected=False,
            timestamp_ms=timestamp,
        )
    )

    timestamp += 50

    # Second repetition
    add_frames(False, 8)
    add_frames(True, 12)
    add_frames(False, 12)

    return PoseSequence(
        name="synthetic_squat_two_reps",

        exercise_slug="squat",

        expected_reps=2,

        frames=frames,
    )


if __name__ == "__main__":

    sequence = build_sample()

    output_path = (
        Path(__file__).resolve().parents[1]
        / "tests"
        / "fixtures"
        / "pose"
        / "squat_sample.json"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        sequence.model_dump_json(indent=2),
        encoding="utf-8",
    )

    print(f"Sample created: {output_path}")

    print(f"Total frames: {len(sequence.frames)}")

    print(f"Expected repetitions: {sequence.expected_reps}")
