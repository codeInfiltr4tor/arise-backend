

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import exercises, auth, ai, workouts, users, plans, favourites

# ── Import all models BEFORE create_all() ──────────────────────
# This single import triggers app/models/__init__.py which loads
# every model class, registering all tables into Base.metadata
import app.models  # noqa: F401

# Creates all tables in Postgres if they don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ARISE API", version="1.0")

# Allows your Angular app (localhost:4200) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(exercises.router)
app.include_router(auth.router)
app.include_router(ai.router)
app.include_router(workouts.router)
app.include_router(users.router)
app.include_router(plans.router)
app.include_router(favourites.router)

@app.get("/")
def root():
    return {"status": "ARISE API running"}

    