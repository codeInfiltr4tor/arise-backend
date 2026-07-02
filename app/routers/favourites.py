
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.workout_log import Favourite
from app.models.exercise import Exercise
from app.models.user import User
from app.auth import get_current_user

router = APIRouter(prefix="/favourites", tags=["favourites"])

class FavouriteResponse(BaseModel):
    exercise_id: UUID
    name: str
    muscle_groups: List[str]
    block: str
    saved_at: str

class ToggleFavouriteInput(BaseModel):
    exercise_id: UUID

@router.get("/", response_model=List[FavouriteResponse])
def get_favourites(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    favs = db.query(Favourite).filter(Favourite.user_id == current_user.id).all()
    results = []
    for f in favs:
        ex = db.query(Exercise).filter(Exercise.id == f.exercise_id).first()
        if ex:
            results.append({
                "exercise_id": f.exercise_id,
                "name": ex.name,
                "muscle_groups": ex.muscle_groups,
                "block": ex.block,
                "saved_at": f.saved_at.isoformat()
            })
    return results

@router.post("/toggle")
def toggle_favourite(data: ToggleFavouriteInput, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(Favourite).filter(
        Favourite.user_id == current_user.id,
        Favourite.exercise_id == data.exercise_id
    ).first()

    if existing:
        db.delete(existing)
        db.commit()
        return {"favourited": False}
    else:
        db.add(Favourite(user_id=current_user.id, exercise_id=data.exercise_id))
        db.commit()
        return {"favourited": True}
        