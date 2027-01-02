from datetime import (
    datetime,
    timedelta,
    timezone,
    time,
)

from sqlalchemy.orm import Session

from app.repositories import dashboard_repository

from app.schemas.dashboard import (
    DashboardStats,
    DailyActivity,
    RecentWorkout,
    DashboardResponse,
)


def get_dashboard_summary(
    db: Session,
    user_id: int,
) -> DashboardResponse:

    # Lifetime workout statistics

    session_stats = (
        dashboard_repository.get_session_statistics(
            db=db,
            user_id=user_id,
        )
    )

    set_stats = (
        dashboard_repository.get_set_statistics(
            db=db,
            user_id=user_id,
        )
    )

    stats = DashboardStats(
        total_workouts=session_stats["total_workouts"],
        active_workouts=session_stats["active_workouts"],
        total_reps=set_stats["total_reps"],
        total_sets=set_stats["total_sets"],
        total_duration_seconds=round(
            set_stats["total_duration_seconds"],
            2,
        ),
    )

    # Last seven calendar days, including today (UTC)

    today = datetime.now(timezone.utc).date()

    start_date = today - timedelta(days=6)

    start_at = datetime.combine(
        start_date,
        time.min,
        tzinfo=timezone.utc,
    )

    end_at = datetime.combine(
        today + timedelta(days=1),
        time.min,
        tzinfo=timezone.utc,
    )

    activity_rows = (
        dashboard_repository.get_weekly_activity(
            db=db,
            user_id=user_id,
            start_at=start_at,
            end_at=end_at,
        )
    )

    activity_map = {
        row["date"]: row
        for row in activity_rows
    }

    weekly_activity = []

    # Include days with zero workout activity.

    for offset in range(7):

        current_date = start_date + timedelta(
            days=offset
        )

        row = activity_map.get(current_date)

        weekly_activity.append(
            DailyActivity(
                date=current_date,
                reps=row["reps"] if row else 0,
                sets=row["sets"] if row else 0,
                duration_seconds=(
                    round(row["duration_seconds"], 2)
                    if row
                    else 0.0
                ),
            )
        )

    # Recent workout sessions

    sessions = dashboard_repository.get_recent_workouts(
        db=db,
        user_id=user_id,
        limit=5,
    )

    recent_workouts = []

    for session in sessions:

        workout_sets = session.workout_sets

        exercise_names = list(
            dict.fromkeys(
                workout_set.exercise.name
                for workout_set in workout_sets
                if workout_set.exercise is not None
            )
        )

        exercise_name = (
            ", ".join(exercise_names)
            if exercise_names
            else "Unknown exercise"
        )

        total_reps = sum(
            workout_set.completed_reps
            for workout_set in workout_sets
        )

        completed_sets = sum(
            workout_set.status == "completed"
            for workout_set in workout_sets
        )

        duration = sum(
            workout_set.duration_seconds
            for workout_set in workout_sets
        )

        recent_workouts.append(
            RecentWorkout(
                id=session.id,
                exercise_name=exercise_name,
                status=session.status,
                total_reps=total_reps,
                completed_sets=completed_sets,
                target_sets=len(workout_sets),
                duration_seconds=round(duration, 2),
                started_at=session.started_at,
                completed_at=session.completed_at,
            )
        )

    active_workout_id = (
        dashboard_repository.get_latest_active_workout_id(
            db=db,
            user_id=user_id,
        )
    )

    return DashboardResponse(
        stats=stats,
        weekly_activity=weekly_activity,
        recent_workouts=recent_workouts,
        active_workout_id=active_workout_id,
    )