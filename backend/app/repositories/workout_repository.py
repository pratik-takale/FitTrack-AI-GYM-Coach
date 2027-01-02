
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from app.models.exercise import Exercise
from app.models.workout_session import WorkoutSession
from app.models.workout_set import WorkoutSet
from app.schemas.workout import WorkoutSessionStatus

def get_active_exercise(
    db: Session,
    exercise_slug: str,
):
    statement = select(Exercise).where(
        Exercise.slug == exercise_slug,
        Exercise.is_active.is_(True),
    )

    return db.scalar(statement)


def create_session(
    db: Session,
    user_id: int,
    exercise_id: int,
    target_sets: int,
    reps_per_set: int,
):
    session = WorkoutSession(
        user_id=user_id,
        status="active",
    )

    db.add(session)
    db.flush()

    workout_sets = [
        WorkoutSet(
            session_id=session.id,
            exercise_id=exercise_id,
            set_number=set_number,
            target_reps=reps_per_set,
            completed_reps=0,
            duration_seconds=0.0,
            status="pending",
        )
        for set_number in range(1, target_sets + 1)
    ]

    db.add_all(workout_sets)
    db.flush()

    return session


def get_owned_session(
    db: Session,
    session_id: int,
    user_id: int,
    for_update: bool = False,
):
    statement = (
        select(WorkoutSession)
        .where(
            WorkoutSession.id == session_id,
            WorkoutSession.user_id == user_id,
        )
        .options(
            selectinload(WorkoutSession.workout_sets)
        )
    )

    if for_update:
        statement = statement.with_for_update()

    return db.scalar(statement)


def get_workout_history(
    db: Session,
    user_id: int,
    page: int = 1,
    page_size: int = 20,
):
    statement = (
        select(WorkoutSession)
        .where(
            WorkoutSession.user_id == user_id
        )
        .options(
            selectinload(WorkoutSession.workout_sets)
        )
        .order_by(
            WorkoutSession.started_at.desc(),
            WorkoutSession.id.desc(),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    return db.scalars(statement).all()


def count_workout_sessions(
    db: Session,
    user_id: int,
):
    statement = (
        select(func.count())
        .select_from(WorkoutSession)
        .where(
            WorkoutSession.user_id == user_id
        )
    )

    return db.scalar(statement) or 0
def get_active_sessions(
    db: Session,
    user_id: int,
) -> list[WorkoutSession]:

    statement = (
        select(WorkoutSession)
        .options(
            selectinload(
                WorkoutSession.workout_sets
            )
        )
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.status
            == WorkoutSessionStatus.ACTIVE.value,
        )
        .order_by(
            WorkoutSession.started_at.desc(),
            WorkoutSession.id.desc(),
        )
    )

    return list(db.scalars(statement).all())