
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.exercise import ExerciseResponse
from app.repositories import exercise_repository


router = APIRouter(
    prefix="/exercises",
    tags=["Exercises"]
)


@router.get("/", response_model=list[ExerciseResponse])
def list_exercises(db: Session = Depends(get_db)):
    return exercise_repository.get_all_exercises(db)


@router.get("/{slug}", response_model=ExerciseResponse)
def get_exercise(slug: str, db: Session = Depends(get_db)):
    exercise = exercise_repository.get_exercise_by_slug(db, slug)

    if exercise is None:
        raise HTTPException(
            status_code=404,
            detail="Exercise not found"
        )

    return exercise
