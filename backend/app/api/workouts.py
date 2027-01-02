from contextlib import contextmanager

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User

from app.repositories import workout_repository

from app.services import (
    workout_service,
    coach_feedback_service,
)

from app.schemas.workout import (
    WorkoutCreate,
    WorkoutSessionResponse,
    WorkoutProgressResponse,
    WorkoutHistoryResponse,
)

from app.schemas.coach import (
    CoachHistoryResponse,
)


router = APIRouter(
    prefix="/workouts",
    tags=["Workouts"],
)


# --------------------------------------------------
# Error Handling
# --------------------------------------------------

@contextmanager
def handle_workout_errors():

    try:
        yield

    except workout_service.WorkoutNotFoundError as exc:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except workout_service.ExerciseUnavailableError as exc:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except workout_service.InvalidWorkoutStateError as exc:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


# --------------------------------------------------
# Create Workout
# --------------------------------------------------

@router.post(
    "",
    response_model=WorkoutSessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a workout session",
)
def create_workout(
    payload: WorkoutCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    with handle_workout_errors():

        return workout_service.create_workout(
            db=db,
            user_id=current_user.id,
            payload=payload,
        )


# --------------------------------------------------
# Workout History
# --------------------------------------------------

@router.get(
    "",
    response_model=WorkoutHistoryResponse,
    summary="Get workout history",
)
def get_workout_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return workout_service.get_history(
        db=db,
        user_id=current_user.id,
        page=page,
        page_size=page_size,
    )


# --------------------------------------------------
# Active Workouts
# --------------------------------------------------

@router.get(
    "/active",
    response_model=list[WorkoutSessionResponse],
    summary="Get active workout sessions",
)
def get_active_workouts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return workout_repository.get_active_sessions(
        db=db,
        user_id=current_user.id,
    )


# --------------------------------------------------
# Workout Details
# --------------------------------------------------

@router.get(
    "/{session_id}",
    response_model=WorkoutSessionResponse,
    summary="Get workout session details",
)
def get_workout(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    with handle_workout_errors():

        return workout_service.get_workout(
            db=db,
            session_id=session_id,
            user_id=current_user.id,
        )


# --------------------------------------------------
# Workout Progress
# --------------------------------------------------

@router.get(
    "/{session_id}/progress",
    response_model=WorkoutProgressResponse,
    summary="Get workout progress",
)
def get_workout_progress(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    with handle_workout_errors():

        return workout_service.get_progress(
            db=db,
            session_id=session_id,
            user_id=current_user.id,
        )


# --------------------------------------------------
# Cancel Workout
# --------------------------------------------------

@router.post(
    "/{session_id}/cancel",
    response_model=WorkoutSessionResponse,
    summary="Cancel an active workout",
)
def cancel_workout(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    with handle_workout_errors():

        return workout_service.cancel_workout(
            db=db,
            session_id=session_id,
            user_id=current_user.id,
        )


# --------------------------------------------------
# AI Coach Feedback History
# --------------------------------------------------

@router.get(
    "/{session_id}/coach-feedback",
    response_model=CoachHistoryResponse,
    summary="Get AI coaching feedback history",
)
def get_coach_feedback_history(
    session_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    with handle_workout_errors():

        return coach_feedback_service.get_feedback_history(
            db=db,
            user_id=current_user.id,
            session_id=session_id,
            page=page,
            page_size=page_size,
        )