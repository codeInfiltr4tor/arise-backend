

# WorkoutLog + SetLog — actual completed sessions with real weights lifted
# This is the data that powers the strength graph and AI context

from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base

class WorkoutLog(Base):
    __tablename__ = "workout_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    plan_id = Column(UUID(as_uuid=True), ForeignKey("custom_plans.id"), nullable=True)

    plan_name = Column(String, default='')
    xp_earned = Column(Integer, default=0)
    
    started_at = Column(DateTime, nullable=True)      # NEW — when workout began
    completed_at = Column(DateTime, server_default=func.now())  # when it finished
    duration_minutes = Column(Integer, default=0)      # NEW — computed on save


    set_logs = relationship("SetLog", back_populates="workout_log", cascade="all, delete")


class SetLog(Base):
    __tablename__ = "set_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workout_log_id = Column(UUID(as_uuid=True), ForeignKey("workout_logs.id"), nullable=False)
    exercise_id = Column(UUID(as_uuid=True), ForeignKey("exercises.id"), nullable=False)

    set_number = Column(Integer, default=1)
    weight_kg = Column(Float, default=0)
    reps_logged = Column(Integer, default=0)

    workout_log = relationship("WorkoutLog", back_populates="set_logs")
    exercise = relationship("Exercise")


class Favourite(Base):
    __tablename__ = "favourites"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    exercise_id = Column(UUID(as_uuid=True), ForeignKey("exercises.id"), nullable=False)
    saved_at = Column(DateTime, server_default=func.now())


    