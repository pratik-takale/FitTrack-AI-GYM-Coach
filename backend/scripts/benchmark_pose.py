
import argparse
import json

from pathlib import Path

from app.schemas.replay import PoseSequence
from app.services.pose_replay_service import run_replay


def main():

    parser = argparse.ArgumentParser(
        description="FitTrack Pose Detection Benchmark"
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to pose sequence JSON file",
    )

    parser.add_argument(
        "--mode",
        choices=[
            "raw",
            "landmark",
            "angle",
            "all",
        ],
        default="all",
    )

    args = parser.parse_args()

    input_path = Path(args.input)

    sequence = PoseSequence.model_validate_json(
        input_path.read_text(
            encoding="utf-8"
        )
    )

    modes = (
        ["raw", "landmark", "angle"]
        if args.mode == "all"
        else [args.mode]
    )

    results = [
        run_replay(sequence, mode).model_dump()
        for mode in modes
    ]

    print(
        json.dumps(
            results,
            indent=2,
        )
    )


if __name__ == "__main__":

    main()
