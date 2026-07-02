
# This file ensures every model is imported ONCE, in the correct order,
# before Base.metadata.create_all() runs anywhere in the app.
# Without this, SQLAlchemy may not know about tables referenced
# only by string in ForeignKey("table_name.column") — like "custom_plans.id"

from app.models.user import User
from app.models.exercise import Exercise
from app.models.plan import CustomPlan, PlanExercise
from app.models.workout_log import WorkoutLog, SetLog, Favourite

