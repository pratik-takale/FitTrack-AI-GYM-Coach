from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schemas.workout import WorkoutSessionStatus


class DashboardStats(BaseModel):

    total_workouts: int = Field(ge=0)

    active_workouts: int = Field(ge=0)

    total_reps: int = Field(ge=0)

    total_sets: int = Field(ge=0)

    total_duration_seconds: float = Field(ge=0)


class DailyActivity(BaseModel):

    date: date

    reps: int = Field(ge=0)

    sets: int = Field(ge=0)

    duration_seconds: float = Field(ge=0)


class RecentWorkout(BaseModel):

    id: int

    exercise_name: str

    status: WorkoutSessionStatus

    total_reps: int = Field(ge=0)

    completed_sets: int = Field(ge=0)

    target_sets: int = Field(ge=0)

    duration_seconds: float = Field(ge=0)

    started_at: datetime

    completed_at: datetime | None = None


class DashboardResponse(BaseModel):

    stats: DashboardStats

    weekly_activity: list[DailyActivity]

    recent_workouts: list[RecentWorkout]

    active_workout_id: int | None = None