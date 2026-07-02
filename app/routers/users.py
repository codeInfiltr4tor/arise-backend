
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models.user import User
from app.auth import get_current_user

from datetime import datetime, timedelta
from app.models.workout_log import WorkoutLog

router = APIRouter(prefix="/users", tags=["users"])

class XPUpdate(BaseModel):
    xp_to_add: int

# Rank thresholds — mirrors your Angular RANK_XP_THRESHOLDS
RANK_THRESHOLDS = {
    'E': 0, 'D': 500, 'C': 2000, 'B': 6000, 'A': 15000, 'S': 40000
}

def calculate_rank(xp: int) -> str:
    if xp >= 40000: return 'S'
    if xp >= 15000: return 'A'
    if xp >= 6000:  return 'B'
    if xp >= 2000:  return 'C'
    if xp >= 500:   return 'D'
    return 'E'

@router.patch("/me/xp")
def add_xp(update: XPUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    current_user.xp += update.xp_to_add
    current_user.rank = calculate_rank(current_user.xp)
    db.commit()
    db.refresh(current_user)
    return current_user

# Add Streak Calculation to Backend

def calculate_streak(user_id, db: Session) -> int:
    """
    Counts consecutive calendar days with at least one workout,
    counting backward from today. Today not having a workout yet
    doesn't break the streak — yesterday must have one though.
    """
    logs = (
        db.query(WorkoutLog.completed_at)
        .filter(WorkoutLog.user_id == user_id)
        .order_by(WorkoutLog.completed_at.desc())
        .all()
    )
    if not logs:
        return 0

    print(f"Calculate streak error : {logs}");
    
    # Get unique calendar dates (date only, no time) that have a workout
    workout_set = sorted({completed_at.date() for (completed_at,) in logs}, reverse=True)

    today = datetime.utcnow().date()
    
    # If today has no workout, start checking from yesterday
    current = today if today in workout_set else today - timedelta(days=1)

    streak = 0

    while current in workout_set:
        streak += 1
        current -= timedelta(days=1)

    return streak

    # today = datetime.utcnow().date()
    # streak = 0
    # expected_date = today

    # for d in workout_dates:
    #     if d == expected_date:
    #         streak += 1
    #         expected_date -= timedelta(days=1)
    #     elif d == expected_date + timedelta(days=1):
    #         # Allows today to be "not yet trained" without breaking streak
    #         continue
    #     else:
    #         break

    # return streak


@router.get("/me/streak")
def get_my_streak(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    streak = calculate_streak(current_user.id, db)
    current_user.streak = streak
    db.commit()
    return {"streak": streak}



    