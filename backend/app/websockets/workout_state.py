from dataclasses import dataclass, field
from time import monotonic

from app.schemas.workout import WorkoutProgressResponse


@dataclass
class PersistentWorkoutState:

    session_id: int

    set_id: int

    stream_token: str

    initial_reps: int

    target_reps: int

    progress: WorkoutProgressResponse

    last_validated_at: float = field(
        default_factory=monotonic
    )

    def calculate_completed_reps(
        self,
        detected_reps: int,
    ) -> int:

        return min(
            self.target_reps,
            self.initial_reps + detected_reps,
        )

    def is_set_completed(
        self,
        detected_reps: int,
    ) -> bool:

        return (
            self.calculate_completed_reps(detected_reps)
            >= self.target_reps
        )