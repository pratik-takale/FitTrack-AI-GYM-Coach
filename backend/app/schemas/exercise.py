
from pydantic import BaseModel, ConfigDict


class ExerciseResponse(BaseModel):
    id: int
    name: str
    slug: str
    category: str
    difficulty: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)
