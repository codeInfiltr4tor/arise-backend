import os
import json
import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models.exercise import Exercise
from app.models.workout_log import WorkoutLog, SetLog

router = APIRouter(prefix="/ai", tags=["ai"])

# ── Request/response shapes ─────────────────────────────────────

class RecentWorkoutInput(BaseModel):
    date: str
    plan_name: str
    exercise_names: List[str]
    muscle_groups: List[str]
    combat_styles: List[str]
    intensity: str

class SmartPlanRequest(BaseModel):
    rank: str
    goal: str
    equipment: str
    focus_combat: str
    injuries: str
    energy_level: str
    recent_workouts: List[RecentWorkoutInput] = []
    ai_provider: str = "groq"   # lets frontend pick provider per request

class GeneratedExercise(BaseModel):
    name: str
    sets: str
    reps: str
    rest: str
    note: str

class GeneratedBlock(BaseModel):
    type: str
    focus: str
    exercises: List[GeneratedExercise]

class SmartGeneratedPlan(BaseModel):
    today_focus: str
    why_this_today: str
    avoided_muscles: List[str]
    estimated_minutes: int
    intensity_level: str
    blocks: List[GeneratedBlock]
    nutrition_tip: str
    recovery_tip: str
    tomorrow_hint: str


# ── Provider configs — same idea as your Angular ai.config.ts ────
PROVIDER_CONFIGS = {
    "groq": {
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "model": "meta-llama/llama-4-scout-17b-16e-instruct",
        "key_env": "GROQ_API_KEY",
        "format": "openai"
    },
    "claude": {
        "url": "https://api.anthropic.com/v1/messages",
        "model": "claude-sonnet-4-6",
        "key_env": "CLAUDE_API_KEY",
        "format": "anthropic"
    },
    "openai": {
        "url": "https://api.openai.com/v1/chat/completions",
        "model": "gpt-3.5-turbo",
        "key_env": "OPENAI_API_KEY",
        "format": "openai"
    }
}


def get_muscles_to_avoid(recent: List[RecentWorkoutInput]) -> List[str]:
    """Collects muscle groups from the last 2 workouts — needs recovery"""
    last_two = recent[:2]
    muscles = set()
    for w in last_two:
        muscles.update(w.muscle_groups)
    return list(muscles)


def get_combat_styles_to_avoid(recent: List[RecentWorkoutInput]) -> List[str]:
    """Collects combat styles from last 2 workouts — rotate away from these"""
    last_two = recent[:2]
    styles = set()
    for w in last_two:
        styles.update(w.combat_styles)
    return list(styles)


def build_prompt(request: SmartPlanRequest, exercises: List[Exercise]) -> str:
    """Builds the full prompt using real DB exercises + real history"""

    muscles_to_avoid = get_muscles_to_avoid(request.recent_workouts)
    styles_to_avoid = get_combat_styles_to_avoid(request.recent_workouts)

    # Filter exercises that don't hit avoided muscles
    available = [
        ex for ex in exercises
        if not any(m in ex.muscle_groups for m in muscles_to_avoid)
    ]

    exercise_list = "\n".join([
        f"- {ex.name} | category: {ex.category} | block: {ex.block} | "
        f"targets: {', '.join(ex.muscle_groups)} | equipment: {ex.equipment} | "
        f"difficulty: {ex.difficulty}"
        for ex in available[:80]
    ])

    history_text = "\n\n".join([
        f"• {w.date}: {w.plan_name}\n"
        f"  Exercises: {', '.join(w.exercise_names)}\n"
        f"  Muscles worked: {', '.join(w.muscle_groups)}\n"
        f"  Combat: {', '.join(w.combat_styles) or 'none'}\n"
        f"  Intensity: {w.intensity}"
        for w in request.recent_workouts
    ]) or "No recent workouts — first session."

    energy_instructions = {
        "tired":  "User is TIRED — reduce intensity 20%, prioritise technique over heavy load, add mobility.",
        "normal": "User feels NORMAL — standard programming.",
        "fresh":  "User feels FRESH — push harder, increase load where appropriate."
    }

    return f"""You are ARISE — an elite MMA and strength coach AI.
Generate ONE training session for TODAY ONLY using ONLY exercises from the library below.

━━━ AVAILABLE EXERCISE LIBRARY ━━━
{exercise_list}

━━━ USER PROFILE ━━━
Rank: {request.rank}
Goal: {request.goal}
Equipment: {request.equipment}
Combat focus: {request.focus_combat}
Injuries: {request.injuries or 'none'}

━━━ RECENT TRAINING HISTORY ━━━
{history_text}

━━━ TODAY'S CONSTRAINTS ━━━
Avoid these muscle groups (worked in last 48h): {', '.join(muscles_to_avoid) or 'none'}
Rotate away from these combat styles (used recently): {', '.join(styles_to_avoid) or 'none'}
{energy_instructions[request.energy_level]}

━━━ RULES ━━━
1. Pick 6-8 exercises TOTAL from the library above — use the exact names as listed
2. Mix strength and combat blocks based on combat focus setting
3. Never repeat muscle groups worked in the last 48 hours
4. Explain WHY this session makes sense given the history

Respond ONLY in this exact JSON, no extra text:
{{
  "today_focus": "short name e.g. Leg Power + Muay Thai",
  "why_this_today": "2-3 sentences explaining the choice given recent history",
  "avoided_muscles": ["list", "of", "muscles", "skipped"],
  "estimated_minutes": 70,
  "intensity_level": "{request.energy_level}",
  "blocks": [
    {{
      "type": "strength",
      "focus": "short description",
      "exercises": [
        {{"name": "exact name from library", "sets": "4", "reps": "8", "rest": "90s", "note": "fighter application note"}}
      ]
    }}
  ],
  "nutrition_tip": "practical tip",
  "recovery_tip": "practical tip",
  "tomorrow_hint": "what to train tomorrow based on today"
}}"""


async def call_groq(prompt: str, api_key: str, model: str) -> str:
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            PROVIDER_CONFIGS["groq"]["url"],
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": "You are ARISE, an elite combat sports and gym training AI. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "response_format": {"type": "json_object"}
            }
        )
        if response.status_code != 200:
            raise HTTPException(status_code=502, detail=f"Groq API error: {response.text}")
        data = response.json()
        return data["choices"][0]["message"]["content"]


async def call_claude(prompt: str, api_key: str, model: str) -> str:
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            PROVIDER_CONFIGS["claude"]["url"],
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "max_tokens": 1500,
                "messages": [{"role": "user", "content": prompt}]
            }
        )
        if response.status_code != 200:
            raise HTTPException(status_code=502, detail=f"Claude API error: {response.text}")
        data = response.json()
        return data["content"][0]["text"]


def parse_ai_response(raw_text: str) -> dict:
    """Strips markdown fences and extracts JSON safely"""
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1:
        cleaned = cleaned[start:end + 1]
    return json.loads(cleaned)


def get_fallback_plan(request: SmartPlanRequest) -> dict:
    """Returned when AI call fails — keeps the app functional"""
    muscles_avoided = get_muscles_to_avoid(request.recent_workouts)
    return {
        "today_focus": "Full Body Conditioning",
        "why_this_today": "Using a safe default session while AI is unavailable. Based on your history, this avoids recently trained muscle groups.",
        "avoided_muscles": muscles_avoided,
        "estimated_minutes": 60,
        "intensity_level": request.energy_level,
        "blocks": [
            {
                "type": "conditioning",
                "focus": "General conditioning",
                "exercises": [
                    {"name": "Burpees", "sets": "4", "reps": "15", "rest": "45s", "note": "Full body conditioning"},
                    {"name": "Farmers Carry", "sets": "4", "reps": "40m", "rest": "90s", "note": "Grip and core"},
                ]
            }
        ],
        "nutrition_tip": "Eat 1.6-2g protein per kg bodyweight today.",
        "recovery_tip": "Stretch for 10 minutes before bed.",
        "tomorrow_hint": "Resume normal training tomorrow."
    }


# ── Main endpoint ────────────────────────────────────────────────
@router.post("/generate-daily-plan", response_model=SmartGeneratedPlan)
async def generate_daily_plan(request: SmartPlanRequest, db: Session = Depends(get_db)):

    # Fetch all exercises from YOUR database
    exercises = db.query(Exercise).all()
    if not exercises:
        raise HTTPException(status_code=400, detail="No exercises found in database. Seed the database first.")

    prompt = build_prompt(request, exercises)

    config = PROVIDER_CONFIGS.get(request.ai_provider, PROVIDER_CONFIGS["groq"])
    api_key = os.getenv(config["key_env"])

    if not api_key:
        raise HTTPException(status_code=500, detail=f"Missing API key for {request.ai_provider}. Check your .env file.")

    try:
        if request.ai_provider == "claude":
            raw_text = await call_claude(prompt, api_key, config["model"])
        else:
            raw_text = await call_groq(prompt, api_key, config["model"])

        parsed = parse_ai_response(raw_text)
        return parsed

    except json.JSONDecodeError:
        # AI returned malformed JSON — use fallback
        return get_fallback_plan(request)
    except HTTPException:
        raise
    except Exception as e:
        print(f"[AI Error] {e}")
        return get_fallback_plan(request)


# ── Endpoint to fetch real workout history for context ───────────
@router.get("/recent-history/{user_id}")
def get_recent_history(user_id: str, limit: int = 3, db: Session = Depends(get_db)):
    """Fetches last N completed workouts with exercise details for AI context"""

    logs = (
        db.query(WorkoutLog)
        .filter(WorkoutLog.user_id == user_id)
        .order_by(WorkoutLog.completed_at.desc())
        .limit(limit)
        .all()
    )

    results = []
    for log in logs:
        set_logs = db.query(SetLog).filter(SetLog.workout_log_id == log.id).all()

        # Get unique exercises and their muscle groups from this workout
        exercise_ids = list(set(sl.exercise_id for sl in set_logs))
        exercises = db.query(Exercise).filter(Exercise.id.in_(exercise_ids)).all()

        muscle_groups = list(set(m for ex in exercises for m in ex.muscle_groups))
        combat_styles = list(set(
            ex.category for ex in exercises
            if ex.block == 'combat'
        ))

        # Determine intensity from XP earned
        intensity = "heavy" if log.xp_earned >= 350 else "moderate" if log.xp_earned >= 200 else "light"

        days_ago = (datetime.utcnow() - log.completed_at).days
        date_label = "Today" if days_ago == 0 else "Yesterday" if days_ago == 1 else f"{days_ago} days ago"

        results.append({
            "date": date_label,
            "plan_name": log.plan_name,
            "exercise_names": [ex.name for ex in exercises],
            "muscle_groups": muscle_groups,
            "combat_styles": combat_styles,
            "intensity": intensity
        })

    return results

    