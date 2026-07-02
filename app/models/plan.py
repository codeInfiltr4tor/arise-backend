

# CustomPlan + PlanExercise — user-created or AI-generated workout plans

from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Boolean, Text, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base

class CustomPlan(Base):
    __tablename__ = "custom_plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    name = Column(String, nullable=False)
    description = Column(Text, default='')
    source = Column(String, default='manual')  # 'ai' | 'manual' | 'template'
    difficulty = Column(String, default='intermediate')

    estimated_minutes = Column(Integer, default=60)
    total_xp = Column(Integer, default=0)
    is_favourite = Column(Boolean, default=False)
    tags = Column(ARRAY(String), default=[])

    times_completed = Column(Integer, default=0)
    last_used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    # relationship = lets us do plan.exercises in Python and get all linked rows
    exercises = relationship("PlanExercise", back_populates="plan", cascade="all, delete")


class PlanExercise(Base):
    __tablename__ = "plan_exercises"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    plan_id = Column(UUID(as_uuid=True), ForeignKey("custom_plans.id"), nullable=False)
    exercise_id = Column(UUID(as_uuid=True), ForeignKey("exercises.id"), nullable=False)

    order_index = Column(Integer, default=0)  # order within the plan
    sets = Column(Integer, default=3)
    reps = Column(String, default='10')
    rest_seconds = Column(Integer, default=60)
    target_weight_kg = Column(Float, default=0)
    notes = Column(Text, default='')

    plan = relationship("CustomPlan", back_populates="exercises")
    exercise = relationship("Exercise")

    