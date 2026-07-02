

# All exercise-related endpoints — this replaces ExerciseDB entirely

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from app.database import get_db
from app.models.exercise import Exercise
from app.schemas.exercise import ExerciseResponse, ExerciseCreate

router = APIRouter(prefix="/exercises", tags=["exercises"])

# GET /exercises — list with filters
# This is your main browse endpoint — replaces ExerciseDB calls
@router.get("/", response_model=List[ExerciseResponse])
def get_exercises(
    category: Optional[str] = Query(None, description="gym, muay-thai, boxing, wrestling, bjj, conditioning"),
    block: Optional[str] = Query(None, description="strength, combat, conditioning, mobility"),
    muscle_group: Optional[str] = Query(None),
    equipment: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    search: Optional[str] = Query(None, description="search by name"),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    db: Session = Depends(get_db)
):
    query = db.query(Exercise)
    print(f"query : {query}")

    # Apply filters only if provided — chains conditionally
    if category:
        query = query.filter(Exercise.category == category)
    if block:
        query = query.filter(Exercise.block == block)
    if equipment:
        query = query.filter(Exercise.equipment == equipment)
    if difficulty:
        query = query.filter(Exercise.difficulty == difficulty)
    if muscle_group:
        # ANY = checks if muscle_group exists anywhere in the array column
        query = query.filter(Exercise.muscle_groups.any(muscle_group))
    if search:
        # ilike = case-insensitive search
        query = query.filter(Exercise.name.ilike(f"%{search}%"))

    return query.offset(offset).limit(limit).all()


# GET /exercises/{id} — single exercise with full details
@router.get("/{exercise_id}", response_model=ExerciseResponse)
def get_exercise(exercise_id: UUID, db: Session = Depends(get_db)):
    ex = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not ex:
        raise HTTPException(status_code=404, detail="Exercise not found")
    return ex


# GET /exercises/categories/list — for filter UI dropdowns
@router.get("/categories/list")
def get_categories(db: Session = Depends(get_db)):
    results = db.query(Exercise.category).distinct().all()
    return [r[0] for r in results]


# GET /exercises/muscle-groups/list
@router.get("/muscle-groups/list")
def get_muscle_groups(db: Session = Depends(get_db)):
    # Flatten all muscle_groups arrays into a unique set
    exercises = db.query(Exercise.muscle_groups).all()
    all_muscles = set()
    for (groups,) in exercises:
        all_muscles.update(groups)
    return sorted(all_muscles)


# POST /exercises — add new exercise (admin use, for adding your custom ones)
@router.post("/", response_model=ExerciseResponse)
def create_exercise(exercise: ExerciseCreate, db: Session = Depends(get_db)):
    db_exercise = Exercise(**exercise.dict())
    db.add(db_exercise)
    db.commit()
    db.refresh(db_exercise)  # refresh = pulls back the generated id
    return db_exercise


# GET /exercises/combat/all — shortcut for all combat exercises (MMA, boxing, etc)
@router.get("/combat/all", response_model=List[ExerciseResponse])
def get_combat_exercises(db: Session = Depends(get_db)):
    return db.query(Exercise).filter(Exercise.block == 'combat').all()

