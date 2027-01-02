from sqlalchemy import select, func

from sqlalchemy.dialects.postgresql import insert

from sqlalchemy.orm import Session

from app.models.coach_feedback import CoachFeedback

from app.schemas.coach import CoachFeedbackResponse


def save_feedback(
    db: Session,
    feedback: CoachFeedbackResponse,
) -> bool:

    statement = (
        insert(CoachFeedback)
        .values(
            event_id=feedback.event_id,
            session_id=feedback.session_id,
            set_id=feedback.set_id,
            event=feedback.event_type.value,
            feedback=feedback.message,
            source=feedback.source,
            model_name=feedback.model_name,
            created_at=feedback.created_at,
        )
        .on_conflict_do_nothing(
            index_elements=["event_id"]
        )
        .returning(CoachFeedback.id)
    )

    inserted_id = db.scalar(statement)

    return inserted_id is not None


def get_session_feedback(
    db: Session,
    session_id: int,
    page: int = 1,
    page_size: int = 20,
) -> list[CoachFeedback]:

    statement = (
        select(CoachFeedback)
        .where(
            CoachFeedback.session_id == session_id
        )
        .order_by(
            CoachFeedback.created_at.desc(),
            CoachFeedback.id.desc(),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    return list(db.scalars(statement).all())


def count_session_feedback(
    db: Session,
    session_id: int,
) -> int:

    statement = (
        select(func.count(CoachFeedback.id))
        .where(
            CoachFeedback.session_id == session_id
        )
    )

    return db.scalar(statement) or 0