# ARISE Backend — FastAPI + PostgreSQL

<div align="center">

![ARISE Backend](https://img.shields.io/badge/ARISE-Backend%20API-8b5cf6?style=for-the-badge&labelColor=050508)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688?style=for-the-badge&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.11+-3776ab?style=for-the-badge&logo=python)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16+-4169e1?style=for-the-badge&logo=postgresql)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-d71f00?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge)

**The AI-powered training engine behind ARISE.**
REST API serving exercise data, workout logs, user auth, AI plan generation,
strength progression analytics, and more.

[Frontend Repo](https://github.com/codeInfiltr4tor/arise-frontend) · [API Docs (Swagger)](#swagger-docs) · [Report Bug](#) · [Request Feature](#)

</div>

---

## Table of Contents

- [What This Backend Does](#what-this-backend-does)
- [Architecture Overview](#architecture-overview)
- [Tech Stack](#tech-stack)
- [Database Schema](#database-schema)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Environment Configuration](#environment-configuration)
- [Database Setup](#database-setup)
- [Seeding Exercise Data](#seeding-exercise-data)
- [Running the Server](#running-the-server)
- [Swagger Docs](#swagger-docs)
- [Authentication Flow](#authentication-flow)
- [Contributing](#contributing)
- [License](#license)

---

## What This Backend Does

The ARISE backend is the data and intelligence layer for the ARISE fitness PWA. It handles:

- **User authentication** — signup, login, JWT token issuance and verification
- **Exercise library** — your custom database of gym, Muay Thai, Boxing, Wrestling, BJJ, and conditioning exercises (no third-party API dependency, no rate limits)
- **Custom workout plans** — full CRUD for user-created and AI-generated plans
- **Workout logging** — records every completed set with real weight, reps, start time, end time, and computed duration
- **AI plan generation** — builds a prompt using real exercises from your own database, sends it to Groq/Claude/OpenAI, returns a structured daily training plan
- **Analytics** — strength progression graphs, personal records, training history, overview stats
- **Streak calculation** — computes consecutive training days from actual workout timestamps on every login
- **XP and rank management** — awards XP, auto-promotes rank when thresholds are crossed
- **Favourites** — per-user exercise bookmarks

Everything is stored in PostgreSQL. There are no third-party fitness data dependencies — your exercise library is entirely under your control.

---

## Architecture Overview

```
Angular Frontend (Port 4200)
         │
         │ HTTP + JWT Bearer token
         ▼
FastAPI Application (Port 8000)
         │
         ├── /auth          User registration, login, /me
         ├── /users         XP updates, streak recalculation
         ├── /exercises     Exercise library with filters
         ├── /plans         Plan CRUD, add/remove exercises
         ├── /workouts      Log sessions, history, analytics
         ├── /favourites    Per-user bookmarks
         └── /ai            Daily plan generation (calls external AI API)
                  │
                  ├── Groq API (LLaMA 3) ──── Free, fast, recommended
                  ├── Anthropic (Claude) ───── Paid, highest quality
                  └── OpenAI (GPT) ──────────── Paid alternative
         │
         ▼
PostgreSQL Database (Port 5432)
  Tables: users, exercises, custom_plans, plan_exercises,
          workout_logs, set_logs, favourites
```

---

## Tech Stack

| Component | Technology | Why |
|-----------|-----------|-----|
| Framework | FastAPI 0.104+ | Auto-generates OpenAPI docs, async support, Pydantic validation |
| Language | Python 3.11+ | Ecosystem for AI/ML libraries, readable, fast to develop |
| ORM | SQLAlchemy 2.0 | Pythonic database queries, relationship management |
| Database | PostgreSQL 16 | JSONB support, array columns, robust foreign keys |
| Migrations | SQL / Alembic | Schema evolution without data loss |
| Auth | python-jose + passlib | JWT tokens, bcrypt password hashing |
| HTTP Client | httpx | Async HTTP for AI provider calls |
| Validation | Pydantic v2 | Request/response schema enforcement |
| Server | Uvicorn | ASGI server, production-ready with gunicorn |
| Environment | python-dotenv | `.env` file management |

---

## Database Schema

```
┌─────────────────┐       ┌──────────────────────┐
│     users       │       │      exercises        │
├─────────────────┤       ├──────────────────────┤
│ id (UUID) PK    │       │ id (UUID) PK         │
│ name            │       │ name                 │
│ email (unique)  │       │ category             │
│ hashed_password │       │ muscle_groups[]      │
│ rank            │       │ equipment            │
│ xp              │       │ difficulty           │
│ streak          │       │ block                │
│ last_workout_at │       │ instructions[]       │
│ created_at      │       │ coaching_cues[]      │
└────────┬────────┘       │ common_mistakes[]    │
         │                │ gym_connection       │
         │                │ gif_url              │
         │                │ default_sets         │
         │                │ default_reps         │
         │                │ default_rest_seconds │
         │                │ xp_reward            │
         │                │ created_at           │
         │                └──────────┬───────────┘
         │                           │
         ├──────────────────────────►│
         │                           │
┌────────▼────────┐       ┌──────────▼───────────┐
│  custom_plans   │       │   plan_exercises      │
├─────────────────┤       ├──────────────────────┤
│ id (UUID) PK    │◄──────│ id (UUID) PK         │
│ user_id FK      │       │ plan_id FK           │
│ name            │       │ exercise_id FK       │
│ description     │       │ order_index          │
│ source          │       │ sets                 │
│ difficulty      │       │ reps                 │
│ estimated_mins  │       │ rest_seconds         │
│ total_xp        │       │ target_weight_kg     │
│ is_favourite    │       │ notes                │
│ tags[]          │       └──────────────────────┘
│ times_completed │
│ last_used_at    │       ┌──────────────────────┐
│ created_at      │       │    workout_logs       │
└─────────────────┘       ├──────────────────────┤
                           │ id (UUID) PK         │
         ┌─────────────────│ user_id FK           │
         │                 │ plan_id FK (nullable)│
         │                 │ plan_name            │
         │                 │ xp_earned            │
         │                 │ started_at           │
         │                 │ completed_at         │
         │                 │ duration_minutes     │
         │                 └──────────┬───────────┘
         │                            │
         │                 ┌──────────▼───────────┐
         │                 │      set_logs         │
         │                 ├──────────────────────┤
         │                 │ id (UUID) PK         │
         │                 │ workout_log_id FK    │
         │                 │ exercise_id FK       │
         │                 │ set_number           │
         │                 │ weight_kg            │
         │                 │ reps_logged          │
         │                 └──────────────────────┘
         │
         │                 ┌──────────────────────┐
         │                 │     favourites        │
         └────────────────►├──────────────────────┤
                           │ id (UUID) PK         │
                           │ user_id FK           │
                           │ exercise_id FK       │
                           │ saved_at             │
                           └──────────────────────┘
```

---

## Project Structure

```
arise-backend/
├── app/
│   ├── main.py                    # FastAPI app, CORS, router registration
│   ├── database.py                # SQLAlchemy engine + session + get_db dependency
│   ├── auth.py                    # JWT creation/verification, password hashing, get_current_user
│   │
│   ├── models/                    # SQLAlchemy table definitions
│   │   ├── __init__.py            # Imports ALL models (required before create_all)
│   │   ├── user.py                # users table
│   │   ├── exercise.py            # exercises table
│   │   ├── plan.py                # custom_plans + plan_exercises tables
│   │   └── workout_log.py         # workout_logs + set_logs + favourites tables
│   │
│   ├── schemas/                   # Pydantic request/response shapes
│   │   ├── exercise.py
│   │   ├── user.py
│   │   └── plan.py
│   │
│   ├── routers/                   # One file per endpoint group
│   │   ├── auth.py                # POST /auth/signup, POST /auth/login, GET /auth/me
│   │   ├── users.py               # PATCH /users/me/xp, GET /users/me/streak
│   │   ├── exercises.py           # GET /exercises, GET /exercises/{id}, POST /exercises
│   │   ├── plans.py               # Full CRUD for plans + plan exercises
│   │   ├── workouts.py            # POST /workouts/log, GET /workouts/history, stats, PRs
│   │   ├── favourites.py          # GET /favourites, POST /favourites/toggle
│   │   └── ai.py                  # POST /ai/generate-daily-plan, GET /ai/recent-history
│   │
│   └── seed_data/
│       └── exercises_seed.py      # Seeds all exercises — run once after setup
│
├── .env                           # Environment variables (never commit this)
├── .env.example                   # Template — commit this instead
├── requirements.txt               # Python dependencies
└── README.md
```

---

## Prerequisites

| Tool | Version | Check | Install |
|------|---------|-------|---------|
| Python | 3.11+ | `python3 --version` | [python.org](https://www.python.org/downloads/) |
| pip | Latest | `pip --version` | Comes with Python |
| PostgreSQL | 15 or 16 | `psql --version` | [postgresql.org](https://www.postgresql.org/download/) |
| Git | Any | `git --version` | [git-scm.com](https://git-scm.com) |

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/codeInfiltr4tor/arise-backend.git
cd arise-backend
```

### 2. Create and activate a virtual environment

```bash
# Create venv
python3 -m venv venv

# Activate — Linux/macOS
source venv/bin/activate

# Activate — Windows (Command Prompt)
venv\Scripts\activate.bat

# Activate — Windows (PowerShell)
venv\Scripts\Activate.ps1
```

You should see `(venv)` prepended to your terminal prompt.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Configuration

### 1. Copy the example file

```bash
cp .env.example .env
```

### 2. Edit `.env` with your real values

```env
# ── Database ──────────────────────────────────────────────────────
# Format: postgresql://username:password@host:port/database_name
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/arise_db

# ── JWT Authentication ────────────────────────────────────────────
# Generate a secure random key:
#   python3 -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=your-super-secret-random-key-here-change-this

# ── AI Provider Keys (fill in at least one) ───────────────────────
# Groq — Free, fast, recommended for development
# Sign up: https://console.groq.com
GROQ_API_KEY=your_groq_api_key_here

# Anthropic Claude — High quality, paid
# Sign up: https://console.anthropic.com
CLAUDE_API_KEY=your_claude_api_key_here

# OpenAI — Paid alternative
# Sign up: https://platform.openai.com
OPENAI_API_KEY=your_openai_api_key_here

# HuggingFace — Free tier available
# Sign up: https://huggingface.co/settings/tokens
HF_API_KEY=your_huggingface_token_here

# Ollama — Local LLMs, no key needed
# Install: https://ollama.ai then run: ollama pull llama3
# (no key required, just make sure ollama is running)
```

> **Security:** `.env` is in `.gitignore` by default. Never commit it. Use `.env.example` with blank values for the repository.

---

## Database Setup

### 1. Install and start PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**macOS (Homebrew):**
```bash
brew install postgresql@16
brew services start postgresql@16
```

**Windows:**
Download the installer from [postgresql.org/download/windows](https://www.postgresql.org/download/windows/)

### 2. Create the database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create the database
CREATE DATABASE arise_db;

# Verify it was created
\l

# Exit
\q
```

### 3. Run the application once to create all tables

The application uses SQLAlchemy's `create_all()` to create tables automatically on startup. Just run the server once:

```bash
uvicorn app.main:app --reload
```

You should see no errors and the tables will be created in `arise_db`.

Verify in psql:
```sql
\c arise_db
\dt
```

You should see: `custom_plans, exercises, favourites, plan_exercises, set_logs, users, workout_logs`

### 4. If you need to reset the database (development only)

```sql
-- Connect to arise_db
\c arise_db

-- Drop all tables (WARNING: destroys all data)
DROP TABLE IF EXISTS set_logs, workout_logs, favourites, plan_exercises, custom_plans, exercises, users CASCADE;

-- Then restart the server to recreate them
```

---

## Seeding Exercise Data

The exercise seed script populates your database with the full ARISE exercise library: gym exercises, Muay Thai, Boxing, Wrestling, BJJ, and conditioning movements including Horse Stance, Rice Bucket Training, Tiger Push-Ups, and more.

### Run the seed script

```bash
# Make sure your virtual environment is active and server is NOT running
python -m app.seed_data.exercises_seed
```

Expected output:
```
Seeded 30 exercises
```

### What gets seeded

| Category | Examples |
|----------|---------|
| `gym` | Bench Press, Squat, Deadlift, Pull-Up, OHP, Farmers Carry, Box Jump |
| `muay-thai` | Teep, Roundhouse Kick, Clinch Knees, Shadowboxing |
| `boxing` | Jab, Cross, Slip and Counter, Jab-Cross-Hook Combo |
| `wrestling` | Double Leg Takedown, Single Leg Takedown, Sprawl Drill |
| `bjj` | Closed Guard, Armbar from Guard, Hip Escape (Shrimping) |
| `conditioning` | Horse Stance Hold, Rice Bucket Training, Tiger Push-Up, Pistol Squat, Burpees, Neck Bridges |

### Re-seeding (clears existing exercises first)

The seed script deletes all existing exercises before inserting — safe to run multiple times:

```bash
python -m app.seed_data.exercises_seed
```

### Adding your own exercises

Open `app/seed_data/exercises_seed.py` and add to the `exercises` list:

```python
Exercise(
    name="Your Exercise Name",
    category="gym",                # gym | muay-thai | boxing | wrestling | bjj | conditioning | mobility
    muscle_groups=["chest", "triceps"],
    equipment="barbell",           # barbell | dumbbell | bodyweight | kettlebell | rice_bucket | none
    difficulty="intermediate",     # beginner | intermediate | advanced | elite
    block="strength",              # strength | combat | conditioning | mobility
    instructions=[
        "Step 1 description",
        "Step 2 description",
    ],
    coaching_cues=["Key point 1", "Key point 2"],
    common_mistakes=["Common error 1"],
    gym_connection="How this relates to fighting (for combat exercises)",
    default_sets=4,
    default_reps="8",
    default_rest_seconds=90,
    xp_reward=50
),
```

---

## Running the Server

### Development (with auto-reload)

```bash
uvicorn app.main:app --reload
```

Server starts at `http://localhost:8000`

### Development with custom port

```bash
uvicorn app.main:app --reload --port 8001
```

### Development accessible on local network (for mobile testing)

```bash
uvicorn app.main:app --reload --host 0.0.0.0
```

### Production

```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

> Install gunicorn: `pip install gunicorn`

---

## Swagger Docs

FastAPI automatically generates interactive API documentation. Once the server is running:

| URL | Description |
|-----|-------------|
| `http://localhost:8000/docs` | Swagger UI — interactive, try every endpoint in the browser |
| `http://localhost:8000/redoc` | ReDoc — cleaner read-only reference |
| `http://localhost:8000/openapi.json` | Raw OpenAPI spec — import into Postman or Insomnia |

---

## AI Plan Generation

The AI endpoint is the most sophisticated part of the backend. Here's how it works:

### 1. Query your exercise database
Before calling any AI API, the endpoint fetches exercises from your PostgreSQL database and filters out any that target muscles the user worked in the last 48 hours.

### 2. Build a context-aware prompt
The prompt includes:
- The filtered exercise list (AI can only pick from exercises that actually exist in your DB)
- The user's recent 2-3 workout sessions with muscle groups
- Which muscles to avoid today
- Which combat styles to rotate away from
- Energy level adjustment instructions

### 3. Call the AI provider
Supports Groq, Claude, and OpenAI. The request format is normalised — switching providers only requires changing the `ai_provider` field in the request.

### 4. Parse and return
Strips markdown fences, extracts JSON, validates structure. Falls back to a safe default plan if parsing fails — the app never crashes on AI failure.

### Changing the default AI provider (server-side)

In `app/routers/ai.py`, the `PROVIDER_CONFIGS` dictionary defines all providers. The frontend selects which to use per request via `ai_provider` field. To change the server-side default:

```python
PROVIDER_CONFIGS = {
    "groq": {
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "model": "llama3-8b-8192",   # or llama3-70b-8192 for higher quality
        "key_env": "GROQ_API_KEY",
        "format": "openai"
    },
    # ...
}
```

---

## Authentication Flow

ARISE uses JWT (JSON Web Tokens) for stateless authentication.

```
1. User signs up → password hashed with bcrypt → stored in users table
2. User logs in → password verified → JWT token issued (7 day expiry)
3. Frontend stores token in localStorage
4. Every protected request includes: Authorization: Bearer <token>
5. FastAPI's get_current_user dependency decodes the JWT → looks up user → returns User object
6. If token is invalid or expired → 401 Unauthorized
```

### Token expiry
Tokens expire after 7 days by default. Change in `app/auth.py`:

```python
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7   # 7 days
```

### Generating a secure SECRET_KEY

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output into your `.env` as `SECRET_KEY`. **Never use the same key in development and production.**

---

## Contributing

Contributions are welcome. Please follow this workflow:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make changes — follow the existing router/model/schema pattern
4. Test with Swagger UI at `localhost:8000/docs`
5. Submit a Pull Request

### Code conventions
- One router file per endpoint group (auth, users, exercises, plans, workouts, favourites, ai)
- All database models in `app/models/` — always import in `app/models/__init__.py`
- Pydantic schemas in `app/schemas/` for request/response validation
- `get_current_user` dependency on every protected endpoint
- Never return raw SQLAlchemy objects — always use Pydantic schemas or build dicts

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

**The intelligence layer behind every shadow soldier.**

*Built with FastAPI · PostgreSQL · Python · Groq LLaMA 3*

⬡ ARISE SYSTEM · COMBAT × STRENGTH ⬡

</div>