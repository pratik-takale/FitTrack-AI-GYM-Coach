from datetime import datetime

from sqlalchemy import Date, cast, func, select
from sqlalchemy.orm import Session, selectinload

from app.models.workout_session import WorkoutSession
from app.models.workout_set import WorkoutSet


def get_session_statistics(
    db: Session,
    user_id: int,
):

    statement = select(

        func.count(WorkoutSession.id)
        .filter(WorkoutSession.status == "completed")
        .label("total_workouts"),

        func.count(WorkoutSession.id)
        .filter(WorkoutSession.status == "active")
        .label("active_workouts"),

    ).where(
        WorkoutSession.user_id == user_id
    )

    return db.execute(statement).mappings().one()


def get_set_statistics(
    db: Session,
    user_id: int,
):

    statement = (
        select(

            func.coalesce(
                func.sum(WorkoutSet.completed_reps),
                0,
            ).label("total_reps"),

            func.count(WorkoutSet.id)
            .filter(WorkoutSet.status == "completed")
            .label("total_sets"),

            func.coalesce(
                func.sum(WorkoutSet.duration_seconds),
                0.0,
            ).label("total_duration_seconds"),

        )
        .select_from(WorkoutSet)
        .join(
            WorkoutSession,
            WorkoutSession.id == WorkoutSet.session_id,
        )
        .where(
            WorkoutSession.user_id == user_id
        )
    )

    return db.execute(statement).mappings().one()


def get_weekly_activity(
    db: Session,
    user_id: int,
    start_at: datetime,
    end_at: datetime,
):

    activity_date = cast(
        func.timezone(
            "UTC",
            WorkoutSet.completed_at,
        ),
        Date,
    )

    statement = (
        select(

            activity_date.label("date"),

            func.coalesce(
                func.sum(WorkoutSet.completed_reps),
                0,
            ).label("reps"),

            func.count(
                WorkoutSet.id
            ).label("sets"),

            func.coalesce(
                func.sum(WorkoutSet.duration_seconds),
                0.0,
            ).label("duration_seconds"),

        )
        .select_from(WorkoutSet)
        .join(
            WorkoutSession,
            WorkoutSession.id == WorkoutSet.session_id,
        )
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSet.status == "completed",
            WorkoutSet.completed_at >= start_at,
            WorkoutSet.completed_at < end_at,
        )
        .group_by(activity_date)
        .order_by(activity_date)
    )

    return db.execute(statement).mappings().all()


def get_recent_workouts(
    db: Session,
    user_id: int,
    limit: int = 5,
) -> list[WorkoutSession]:

    statement = (
        select(WorkoutSession)
        .options(
            selectinload(
                WorkoutSession.workout_sets
            ).joinedload(
                WorkoutSet.exercise
            )
        )
        .where(
            WorkoutSession.user_id == user_id
        )
        .order_by(
            WorkoutSession.started_at.desc(),
            WorkoutSession.id.desc(),
        )
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def get_latest_active_workout_id(
    db: Session,
    user_id: int,
) -> int | None:

    statement = (
        select(WorkoutSession.id)
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.status == "active",
        )
        .order_by(
            WorkoutSession.started_at.desc(),
            WorkoutSession.id.desc(),
        )
        .limit(1)
    )

    return db.scalar(statement)