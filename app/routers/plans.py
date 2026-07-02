
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from app.database import get_db
from app.models.plan import CustomPlan, PlanExercise
from app.models.exercise import Exercise
from app.models.user import User
from app.auth import get_current_user

router = APIRouter(prefix="/plans", tags=["plans"])

class PlanExerciseInput(BaseModel):
    exercise_id: UUID
    order_index: int = 0
    sets: int = 3
    reps: str = "10"
    rest_seconds: int = 60
    target_weight_kg: float = 0
    notes: str = ""

class PlanCreate(BaseModel):
    name: str
    description: str = ""
    source: str = "manual"
    difficulty: str = "intermediate"
    tags: List[str] = []
    exercises: List[PlanExerciseInput] = []

class PlanExerciseResponse(BaseModel):
    id: UUID
    exercise_id: UUID
    exercise_name: str
    order_index: int
    sets: int
    reps: str
    rest_seconds: int
    target_weight_kg: float
    notes: str
    muscle_groups: List[str]
    block: str
    xp_reward: int

    class Config:
        from_attributes = True

class PlanResponse(BaseModel):
    id: UUID
    name: str
    description: str
    source: str
    difficulty: str
    estimated_minutes: int
    total_xp: int
    is_favourite: bool
    tags: List[str]
    times_completed: int
    exercises: List[PlanExerciseResponse]

    class Config:
        from_attributes = True

#  Add Exercise to Plan

class AddExerciseInput(BaseModel):
    exercise_id: UUID
    sets: int = 3
    reps: str = "10"
    rest_seconds: int = 60
    target_weight_kg: float = 0
    notes: str = ""

def _calc_plan_stats(exercises: List[PlanExercise], db: Session):
    """Recalculates total_xp and estimated_minutes from exercise rows"""
    total_xp = 0
    total_minutes = 0
    for pe in exercises:
        ex = db.query(Exercise).filter(Exercise.id == pe.exercise_id).first()
        if ex:
            total_xp += ex.xp_reward
        total_minutes += (pe.sets * (pe.rest_seconds + 45)) / 60
    return total_xp, round(total_minutes)


def _build_plan_response(plan: CustomPlan, db: Session) -> dict:
    """Joins plan_exercises with exercises table for full response"""
    exercise_responses = []
    for pe in plan.exercises:
        ex = db.query(Exercise).filter(Exercise.id == pe.exercise_id).first()
        exercise_responses.append({
            "id": pe.id,
            "exercise_id": pe.exercise_id,
            "exercise_name": ex.name if ex else "Unknown",
            "order_index": pe.order_index,
            "sets": pe.sets,
            "reps": pe.reps,
            "rest_seconds": pe.rest_seconds,
            "target_weight_kg": pe.target_weight_kg,
            "notes": pe.notes,
            "muscle_groups": ex.muscle_groups if ex else [],
            "block": ex.block if ex else "strength",
            "xp_reward": ex.xp_reward if ex else 30,
        })

    total_xp, est_minutes = _calc_plan_stats(plan.exercises, db)

    return {
        "id": plan.id,
        "name": plan.name,
        "description": plan.description,
        "source": plan.source,
        "difficulty": plan.difficulty,
        "estimated_minutes": est_minutes,
        "total_xp": total_xp,
        "is_favourite": plan.is_favourite,
        "tags": plan.tags or [],
        "times_completed": plan.times_completed,
        "exercises": exercise_responses,
    }


# ── GET all plans for logged-in user ─────────────────────────────
@router.get("/", response_model=List[PlanResponse])
def get_my_plans(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    plans = db.query(CustomPlan).filter(CustomPlan.user_id == current_user.id).all()
    return [_build_plan_response(p, db) for p in plans]


# ── GET today's plan — most recently created/used, or none ───────
@router.get("/today", response_model=Optional[PlanResponse])
def get_todays_plan(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # No auto-selection — user explicitly picks each day from Dashboard
    return None
    # plan = (
    #     db.query(CustomPlan)
    #     .filter(CustomPlan.user_id == current_user.id)
    #     .order_by(CustomPlan.created_at.desc())
    #     .first()
    # )
    # if not plan:
    #     return None
    # return _build_plan_response(plan, db)


# ── GET single plan ───────────────────────────────────────────────
@router.get("/{plan_id}", response_model=PlanResponse)
def get_plan(plan_id: UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    plan = db.query(CustomPlan).filter(
        CustomPlan.id == plan_id, CustomPlan.user_id == current_user.id
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    return _build_plan_response(plan, db)


# ── CREATE plan ────────────────────────────────────────────────────
@router.post("/", response_model=PlanResponse)
def create_plan(plan: PlanCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    new_plan = CustomPlan(
        user_id=current_user.id,
        name=plan.name,
        description=plan.description,
        source=plan.source,
        difficulty=plan.difficulty,
        tags=plan.tags,
    )
    db.add(new_plan)
    db.commit()
    db.refresh(new_plan)

    for i, pe in enumerate(plan.exercises):
        db.add(PlanExercise(
            plan_id=new_plan.id,
            exercise_id=pe.exercise_id,
            order_index=pe.order_index or i,
            sets=pe.sets,
            reps=pe.reps,
            rest_seconds=pe.rest_seconds,
            target_weight_kg=pe.target_weight_kg,
            notes=pe.notes,
        ))
    db.commit()
    db.refresh(new_plan)

    return _build_plan_response(new_plan, db)


# ── DELETE plan ────────────────────────────────────────────────────
@router.delete("/{plan_id}")
def delete_plan(plan_id: UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    plan = db.query(CustomPlan).filter(
        CustomPlan.id == plan_id, CustomPlan.user_id == current_user.id
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    db.delete(plan)
    db.commit()
    return {"status": "deleted"}


# ── TOGGLE favourite ───────────────────────────────────────────────
@router.patch("/{plan_id}/favourite")
def toggle_favourite(plan_id: UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    plan = db.query(CustomPlan).filter(
        CustomPlan.id == plan_id, CustomPlan.user_id == current_user.id
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    plan.is_favourite = not plan.is_favourite
    db.commit()
    return {"is_favourite": plan.is_favourite}


# ── MARK plan as used (called when starting a workout) ────────────
@router.patch("/{plan_id}/mark-used")
def mark_used(plan_id: UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from datetime import datetime
    plan = db.query(CustomPlan).filter(
        CustomPlan.id == plan_id, CustomPlan.user_id == current_user.id
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    plan.last_used_at = datetime.utcnow()
    plan.times_completed += 1
    db.commit()
    return {"status": "marked used"}

# Right now creating a plan requires the full exercise list upfront. 
# Let's add a dedicated endpoint to append one exercise to an existing plan — 
# much cleaner than the recreate-the-whole-plan workaround from Step 3g

@router.post("/{plan_id}/exercises", response_model=PlanResponse)
def add_exercise_to_plan(
    plan_id: UUID,
    data: AddExerciseInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    plan = db.query(CustomPlan).filter(
        CustomPlan.id == plan_id, CustomPlan.user_id == current_user.id
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    next_order = len(plan.exercises)
    db.add(PlanExercise(
        plan_id=plan_id,
        exercise_id=data.exercise_id,
        order_index=next_order,
        sets=data.sets,
        reps=data.reps,
        rest_seconds=data.rest_seconds,
        target_weight_kg=data.target_weight_kg,
        notes=data.notes,
    ))
    db.commit()
    db.refresh(plan)

    return _build_plan_response(plan, db)


class RemoveExerciseInput(BaseModel):
    plan_exercise_id: UUID

@router.delete("/{plan_id}/exercises/{plan_exercise_id}", response_model=PlanResponse)
def remove_exercise_from_plan(
    plan_id: UUID,
    plan_exercise_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    plan = db.query(CustomPlan).filter(
        CustomPlan.id == plan_id, CustomPlan.user_id == current_user.id
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    pe = db.query(PlanExercise).filter(
        PlanExercise.id == plan_exercise_id, PlanExercise.plan_id == plan_id
    ).first()
    if pe:
        db.delete(pe)
        db.commit()
        db.refresh(plan)

    return _build_plan_response(plan, db)


class UpdateExerciseInput(BaseModel):
    sets: Optional[int] = None
    reps: Optional[str] = None
    rest_seconds: Optional[int] = None
    target_weight_kg: Optional[float] = None
    notes: Optional[str] = None

@router.patch("/{plan_id}/exercises/{plan_exercise_id}", response_model=PlanResponse)
def update_plan_exercise(
    plan_id: UUID,
    plan_exercise_id: UUID,
    data: UpdateExerciseInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    plan = db.query(CustomPlan).filter(
        CustomPlan.id == plan_id, CustomPlan.user_id == current_user.id
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    pe = db.query(PlanExercise).filter(
        PlanExercise.id == plan_exercise_id, PlanExercise.plan_id == plan_id
    ).first()
    if pe:
        update_data = data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(pe, key, value)
        db.commit()
        db.refresh(plan)

    return _build_plan_response(plan, db)



