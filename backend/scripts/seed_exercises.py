
from sqlalchemy.dialects.postgresql import insert

from app.db.session import SessionLocal
from app.models import Exercise


EXERCISES = [
    {
        "name": "Squats",
        "slug": "squat",
        "category": "Lower Body",
        "difficulty": "Beginner",
        "description": "Lower body strength exercise.",
    },
    {
        "name": "Push-ups",
        "slug": "pushup",
        "category": "Upper Body",
        "difficulty": "Beginner",
        "description": "Bodyweight upper body exercise.",
    },
    {
        "name": "Biceps Curls (Dumbbell)",
        "slug": "biceps_curl",
        "category": "Arms",
        "difficulty": "Beginner",
        "description": "Dumbbell biceps exercise.",
    },
    {
        "name": "Shoulder Press",
        "slug": "shoulder_press",
        "category": "Shoulders",
        "difficulty": "Intermediate",
        "description": "Overhead pressing exercise.",
    },
    {
        "name": "Lunges",
        "slug": "lunges",
        "category": "Lower Body",
        "difficulty": "Intermediate",
        "description": "Unilateral lower body exercise.",
    },
]


def seed_exercises():
    with SessionLocal.begin() as db:
        statement = insert(Exercise).values(EXERCISES)

        statement = statement.on_conflict_do_nothing(
            index_elements=["slug"]
        ).returning(Exercise.id)

        result = db.execute(statement)
        inserted_ids = result.scalars().all()

    print(f"Exercises inserted: {len(inserted_ids)}")
    print("Exercise seeding completed successfully.")


if __name__ == "__main__":
    seed_exercises()
