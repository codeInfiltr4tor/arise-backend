
# app/routers/workouts.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from app.database import get_db
from app.models.workout_log import WorkoutLog, SetLog
from app.models.exercise import Exercise

from sqlalchemy import func
from datetime import datetime, timedelta, timezone

router = APIRouter(prefix="/workouts", tags=["workouts"])

class SetLogInput(BaseModel):
    exercise_id: UUID
    set_number: int
    weight_kg: float
    reps_logged: int

class WorkoutLogCreate(BaseModel):
    user_id: UUID
    plan_id: Optional[UUID] = None
    plan_name: str
    xp_earned: int
    started_at: datetime          # NEW — required, sent from frontend
    sets: List[SetLogInput]

@router.post("/log")
def log_workout(workout: WorkoutLogCreate, db: Session = Depends(get_db)):
    completed_at = datetime.now(timezone.utc)

    print(f"/ log logs workout : {completed_at}")
    print(completed_at.tzinfo)

    print(workout.started_at)
    print(workout.started_at.tzinfo)

    duration = round((completed_at - workout.started_at).total_seconds() / 60)



    new_log = WorkoutLog(
        user_id=workout.user_id,
        plan_id=workout.plan_id,
        plan_name=workout.plan_name,
        xp_earned=workout.xp_earned,
        started_at=workout.started_at,
        completed_at=completed_at,
        duration_minutes=max(duration, 1)   # at least 1 minute
    )
    db.add(new_log)
    db.commit()
    db.refresh(new_log)

    for s in workout.sets:
        db.add(SetLog(
            workout_log_id=new_log.id,
            exercise_id=s.exercise_id,
            set_number=s.set_number,
            weight_kg=s.weight_kg,
            reps_logged=s.reps_logged
        ))
    db.commit()

    return {
        "status": "logged",
        "workout_log_id": new_log.id,
        "duration_minutes": new_log.duration_minutes,
        "completed_at": new_log.completed_at
    }

# @router.post("/log")
# def log_workout(workout: WorkoutLogCreate, db: Session = Depends(get_db)):
#     new_log = WorkoutLog(
#         user_id=workout.user_id,
#         plan_id=workout.plan_id,
#         plan_name=workout.plan_name,
#         xp_earned=workout.xp_earned
#     )
#     print(f"Work out logs : {new_log}")
#     db.add(new_log)
#     db.commit()
#     db.refresh(new_log)

#     for s in workout.sets:
#         db.add(SetLog(
#             workout_log_id=new_log.id,
#             exercise_id=s.exercise_id,
#             set_number=s.set_number,
#             weight_kg=s.weight_kg,
#             reps_logged=s.reps_logged
#         ))
#     db.commit()

#     return {"status": "logged", "workout_log_id": new_log.id}


# @router.get("/history/{user_id}")
# def get_workout_history(user_id: UUID, limit: int = 20, db: Session = Depends(get_db)):
#     logs = (
#         db.query(WorkoutLog)
#         .filter(WorkoutLog.user_id == user_id)
#         .order_by(WorkoutLog.completed_at.desc())
#         .limit(limit)
#         .all()
#     )

#     results = []
#     for log in logs:
#         set_logs_with_names = []
#         for sl in log.set_logs:
#             exercise = db.query(Exercise).filter(Exercise.id == sl.exercise_id).first()
#             set_logs_with_names.append({
#                 "id": sl.id,
#                 "exercise_id": sl.exercise_id,
#                 "exercise_name": exercise.name if exercise else "Unknown",
#                 "set_number": sl.set_number,
#                 "weight_kg": sl.weight_kg,
#                 "reps_logged": sl.reps_logged,
#             })

#         results.append({
#             "id": log.id,
#             "plan_id": log.plan_id,
#             "plan_name": log.plan_name,
#             "xp_earned": log.xp_earned,
#             "completed_at": log.completed_at,
#             "set_logs": set_logs_with_names
#         })

#     return results

@router.get("/history/{user_id}")
def get_workout_history(user_id: UUID, limit: int = 20, db: Session = Depends(get_db)):
    logs = (
        db.query(WorkoutLog)
        .filter(WorkoutLog.user_id == user_id)
        .order_by(WorkoutLog.completed_at.desc())
        .limit(limit)
        .all()
    )

    results = []
    for log in logs:
        # Get unique exercises performed in this session
        set_logs_data = []
        seen_exercise_ids = set()
        exercises_done = []

        for sl in log.set_logs:
            exercise = db.query(Exercise).filter(Exercise.id == sl.exercise_id).first()
            ex_name = exercise.name if exercise else "Unknown"
            ex_id_str = str(sl.exercise_id)

            set_logs_data.append({
                "id":          sl.id,
                "exercise_id": sl.exercise_id,
                "exercise_name": ex_name,
                "set_number":  sl.set_number,
                "weight_kg":   sl.weight_kg,
                "reps_logged": sl.reps_logged,
            })

            # Track unique exercises for the summary list
            if ex_id_str not in seen_exercise_ids:
                seen_exercise_ids.add(ex_id_str)
                exercises_done.append({
                    "exercise_id":   ex_id_str,
                    "exercise_name": ex_name,
                    "block":         exercise.block if exercise else "strength",
                    "sets_logged":   sum(
                        1 for s in log.set_logs
                        if str(s.exercise_id) == ex_id_str
                    )
                })

        results.append({
            "id":               log.id,
            "plan_id":          log.plan_id,
            "plan_name":        log.plan_name,
            "xp_earned":        log.xp_earned,
            "started_at":       log.started_at.isoformat() if log.started_at else None,
            "completed_at":     log.completed_at.isoformat() if log.completed_at else None,
            "duration_minutes": log.duration_minutes,
            "exercises_done":   exercises_done,    # summary list
            "set_logs":         set_logs_data      # full detail
        })

    return results

# @router.get("/history/{user_id}")
# def get_workout_history(user_id: UUID, limit: int = 20, db: Session = Depends(get_db)):
#     logs = (
#         db.query(WorkoutLog)
#         .filter(WorkoutLog.user_id == user_id)
#         .order_by(WorkoutLog.completed_at.desc())
#         .limit(limit)
#         .all()
#     )
#     return logs

# Add Strength Progress Endpoint

@router.get("/strength-progress/{user_id}")
def get_strength_progress(user_id: UUID, db: Session = Depends(get_db)):
    """
    Groups all logged sets by exercise, then by week,
    returning the max weight lifted per week — powers the strength graph.
    """

    # Get all set_logs for this user joined through workout_logs
    results = (
        db.query(SetLog, WorkoutLog.completed_at, Exercise.name)
        .join(WorkoutLog, SetLog.workout_log_id == WorkoutLog.id)
        .join(Exercise, SetLog.exercise_id == Exercise.id)
        .filter(WorkoutLog.user_id == user_id)
        .order_by(WorkoutLog.completed_at.asc())
        .all()
    )

    # Group by exercise_id, then by week number
    grouped: dict = {}
    for set_log, completed_at, exercise_name in results:
        ex_id = str(set_log.exercise_id)
        if ex_id not in grouped:
            grouped[ex_id] = {"exercise_name": exercise_name, "weeks": {}}

        # ISO week label e.g. "2025-W23"
        week_key = completed_at.strftime("%Y-W%U")

        # Keep the MAX weight lifted that week for this exercise
        current_max = grouped[ex_id]["weeks"].get(week_key, 0)
        if set_log.weight_kg > current_max:
            grouped[ex_id]["weeks"][week_key] = set_log.weight_kg

    # Convert to a clean array format for the frontend
    output = []
    for ex_id, data in grouped.items():
        weeks_sorted = sorted(data["weeks"].items())  # sort by week key
        week_data = [{"week": w, "weight_kg": kg} for w, kg in weeks_sorted]

        if not week_data:
            continue

        output.append({
            "exercise_id": ex_id,
            "exercise_name": data["exercise_name"],
            "data": [{"date": f"W{i+1}", "weight_kg": w["weight_kg"]} for i, w in enumerate(week_data)],
            "current_max": week_data[-1]["weight_kg"],
            "start_weight": week_data[0]["weight_kg"],
            "improvement": round(week_data[-1]["weight_kg"] - week_data[0]["weight_kg"], 1)
        })

    # Sort by most total volume / most recent activity first
    output.sort(key=lambda x: x["current_max"], reverse=True)
    return output


@router.get("/personal-records/{user_id}")
def get_personal_records(user_id: UUID, db: Session = Depends(get_db)):
    """Returns the max weight ever lifted per exercise — powers the PR tab"""

    results = (
        db.query(
            SetLog.exercise_id,
            Exercise.name,
            func.max(SetLog.weight_kg).label("best_weight"),
        )
        .join(Exercise, SetLog.exercise_id == Exercise.id)
        .join(WorkoutLog, SetLog.workout_log_id == WorkoutLog.id)
        .filter(WorkoutLog.user_id == user_id)
        .group_by(SetLog.exercise_id, Exercise.name)
        .all()
    )

    output = []
    for exercise_id, exercise_name, best_weight in results:
        # Find the reps logged and date for that specific best-weight set
        best_set = (
            db.query(SetLog, WorkoutLog.completed_at)
            .join(WorkoutLog, SetLog.workout_log_id == WorkoutLog.id)
            .filter(
                SetLog.exercise_id == exercise_id,
                WorkoutLog.user_id == user_id,
                SetLog.weight_kg == best_weight
            )
            .order_by(WorkoutLog.completed_at.desc())
            .first()
        )

        if best_set:
            set_log, completed_at = best_set
            output.append({
                "exercise_id": str(exercise_id),
                "exercise_name": exercise_name,
                "best_weight_kg": best_weight,
                "best_reps": set_log.reps_logged,
                "achieved_at": completed_at.isoformat()
            })

    output.sort(key=lambda x: x["best_weight_kg"], reverse=True)
    return output


# @router.get("/stats/{user_id}")
# def get_overview_stats(user_id: UUID, db: Session = Depends(get_db)):
#     """Returns total workouts, total XP, total minutes — powers Overview tab"""

#     logs = db.query(WorkoutLog).filter(WorkoutLog.user_id == user_id).all()

#     total_workouts = len(logs)
#     total_xp = sum(log.xp_earned for log in logs)

#     # Rough estimate: count of sets * 1.5 min average per set
#     total_sets = (
#         db.query(func.count(SetLog.id))
#         .join(WorkoutLog, SetLog.workout_log_id == WorkoutLog.id)
#         .filter(WorkoutLog.user_id == user_id)
#         .scalar()
#     ) or 0
#     total_minutes = round(total_sets * 1.5)

#     # Training type breakdown — strength vs combat
#     breakdown_query = (
#         db.query(Exercise.block, func.count(SetLog.id))
#         .join(SetLog, SetLog.exercise_id == Exercise.id)
#         .join(WorkoutLog, SetLog.workout_log_id == WorkoutLog.id)
#         .filter(WorkoutLog.user_id == user_id)
#         .group_by(Exercise.block)
#         .all()
#     )
#     total_sets_for_pct = sum(count for _, count in breakdown_query) or 1
#     breakdown = [
#         {"label": block, "pct": round((count / total_sets_for_pct) * 100)}
#         for block, count in breakdown_query
#     ]

#     return {
#         "total_workouts": total_workouts,
#         "total_xp": total_xp,
#         "total_minutes": total_minutes,
#         "breakdown": breakdown
#     }

@router.get("/stats/{user_id}")
def get_overview_stats(user_id: UUID, db: Session = Depends(get_db)):

    logs = db.query(WorkoutLog).filter(WorkoutLog.user_id == user_id).all()

    total_workouts = len(logs)
    total_xp       = sum(log.xp_earned for log in logs)

    # ── Real duration from actual start/end timestamps ────────────
    # Sum duration_minutes directly — this is computed on save from
    # (completed_at - started_at) so it's exact, not estimated
    total_minutes = sum(
        log.duration_minutes for log in logs
        if log.duration_minutes is not None
    )

    # ── Training type breakdown ───────────────────────────────────
    breakdown_query = (
        db.query(Exercise.block, func.count(SetLog.id))
        .join(SetLog, SetLog.exercise_id == Exercise.id)
        .join(WorkoutLog, SetLog.workout_log_id == WorkoutLog.id)
        .filter(WorkoutLog.user_id == user_id)
        .group_by(Exercise.block)
        .all()
    )
    total_sets_for_pct = sum(count for _, count in breakdown_query) or 1
    breakdown = [
        {"label": block, "pct": round((count / total_sets_for_pct) * 100)}
        for block, count in breakdown_query
    ]

    return {
        "total_workouts": total_workouts,
        "total_xp":       total_xp,
        "total_minutes":  total_minutes,
        "breakdown":      breakdown
    }
