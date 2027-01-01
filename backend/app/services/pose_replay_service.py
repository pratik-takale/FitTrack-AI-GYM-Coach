
import math
import time

from statistics import mean
from typing import Literal

from app.schemas.replay import (
    PoseSequence,
    MissingPoseFrame,
    BenchmarkResult,
)

from app.services.detection_engine import DetectionEngine


SmoothingMode = Literal[
    "raw",
    "landmark",
    "angle",
]


def run_replay(
    sequence: PoseSequence,
    mode: SmoothingMode = "landmark",
) -> BenchmarkResult:

    if mode not in ("raw", "landmark", "angle"):

        raise ValueError(
            f"Unsupported smoothing mode: {mode}"
        )

    engine = DetectionEngine(
        exercise_slug=sequence.exercise_slug,

        smoothing_enabled=(mode == "landmark"),

        angle_smoothing_enabled=(mode == "angle"),
    )

    frame_latencies = []

    valid_frames = 0
    missing_frames = 0

    for frame in sequence.frames:

        started_at = time.perf_counter()

        if isinstance(frame, MissingPoseFrame):

            result = engine.process_missing_pose(
                frame.timestamp_ms
            )

            missing_frames += 1

        else:

            result = engine.process(frame)

        elapsed_ms = (
            time.perf_counter() - started_at
        ) * 1000

        frame_latencies.append(elapsed_ms)

        if result.pose_valid:
            valid_frames += 1

    predicted_reps = engine.reps

    absolute_error = abs(
        sequence.expected_reps - predicted_reps
    )

    total_frames = len(sequence.frames)

    sorted_latencies = sorted(frame_latencies)

    p95_index = max(
        0,
        math.ceil(0.95 * total_frames) - 1,
    )

    total_processing_seconds = (
        sum(frame_latencies) / 1000
    )

    processing_fps = (
        total_frames / total_processing_seconds
        if total_processing_seconds > 0
        else 0.0
    )

    return BenchmarkResult(
        sequence_name=sequence.name,

        exercise_slug=sequence.exercise_slug,

        smoothing_mode=mode,

        expected_reps=sequence.expected_reps,

        predicted_reps=predicted_reps,

        absolute_error=absolute_error,

        exact_match=(absolute_error == 0),

        total_frames=total_frames,

        valid_frames=valid_frames,

        missing_frames=missing_frames,

        valid_frame_ratio=round(
            valid_frames / total_frames, 4
        ),

        mean_latency_ms=round(
            mean(frame_latencies), 4
        ),

        p95_latency_ms=round(
            sorted_latencies[p95_index], 4
        ),

        processing_fps=round(
            processing_fps, 2
        ),
    )
