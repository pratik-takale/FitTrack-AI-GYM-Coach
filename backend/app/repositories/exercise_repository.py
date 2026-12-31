
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Exercise


def get_all_exercises(db: Session):
    statement = (
        select(Exercise)
        .where(Exercise.is_active.is_(True))
        .order_by(Exercise.id)
    )

    return db.scalars(statement).all()


def get_exercise_by_slug(db: Session, slug: str):
    statement = select(Exercise).where(
        Exercise.slug == slug,
        Exercise.is_active.is_(True)
    )

    return db.scalar(statement)
