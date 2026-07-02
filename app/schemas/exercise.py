# Pydantic = validates incoming/outgoing JSON automatically
# If a request doesn't match this shape, FastAPI rejects it with a clear error

from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from datetime import datetime

class ExerciseBase(BaseModel):
    name: str
    category: str
    muscle_groups: List[str] = []
    equipment: str = 'bodyweight'
    difficulty: str = 'beginner'
    block: str
    instructions: List[str] = []
    coaching_cues: List[str] = []
    common_mistakes: List[str] = []
    gym_connection: Optional[str] = None
    gif_url: Optional[str] = None
    default_sets: int = 3
    default_reps: str = '10'
    default_rest_seconds: int = 60
    xp_reward: int = 30

class ExerciseCreate(ExerciseBase):
    pass

class ExerciseResponse(ExerciseBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True  # allows converting SQLAlchemy model → Pydantic automatically

        