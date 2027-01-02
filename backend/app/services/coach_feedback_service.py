from sqlalchemy.orm import Session

from app.db.session import SessionLocal

from app.core.logging import get_logger

from app.repositories import (
    workout_repository,
    coach_feedback_repository,
)

from app.schemas.coach import (
    CoachFeedbackResponse,
    CoachFeedbackRecord,
    CoachHistoryResponse,
)

from app.services.workout_service import (
    WorkoutNotFoundError,
)


logger = get_logger(__name__)


def persist_coach_feedback(
    user_id: int,
    feedback: CoachFeedbackResponse,
) -> bool:

    with SessionLocal() as db:

        try:

            session = workout_repository.get_owned_session(
                db=db,
                session_id=feedback.session_id,
                user_id=user_id,
                for_update=True,
            )

            if session is None:

                return False

            if session.status == "cancelled":

                return False

            valid_set = any(
                workout_set.id == feedback.set_id
                for workout_set in session.workout_sets
            )

            if not valid_set:

                return False

            saved = (
                coach_feedback_repository.save_feedback(
                    db=db,
                    feedback=feedback,
                )
            )

            db.commit()

            return saved

        except Exception:

            db.rollback()

            logger.error(
                "Coach feedback persistence failed"
            )

            raise


def get_feedback_history(
    db: Session,
    user_id: int,
    session_id: int,
    page: int = 1,
    page_size: int = 20,
) -> CoachHistoryResponse:

    session = workout_repository.get_owned_session(
        db=db,
        session_id=session_id,
        user_id=user_id,
    )

    if session is None:

        raise WorkoutNotFoundError(
            "Workout session not found"
        )

    records = (
        coach_feedback_repository.get_session_feedback(
            db=db,
            session_id=session_id,
            page=page,
            page_size=page_size,
        )
    )

    total = (
        coach_feedback_repository.count_session_feedback(
            db=db,
            session_id=session_id,
        )
    )

    return CoachHistoryResponse(
        items=[
            CoachFeedbackRecord.model_validate(record)
            for record in records
        ],
        total=total,
        page=page,
        page_size=page_size,
    )