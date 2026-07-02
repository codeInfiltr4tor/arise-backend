

# Defines the exercises table — your custom exercise library
# This is where ALL exercise data lives: gym, MMA, boxing, conditioning

from sqlalchemy import Column, String, Integer, Float, ARRAY, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.database import Base

class Exercise(Base):
    __tablename__ = "exercises"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, index=True)

    # category: 'gym' | 'muay-thai' | 'boxing' | 'wrestling' | 'bjj' | 'conditioning' | 'mobility'
    category = Column(String, nullable=False, index=True)

    # muscle_groups: array so one exercise can target multiple e.g. ['chest', 'triceps']
    muscle_groups = Column(ARRAY(String), default=[])

    # equipment: 'barbell' | 'dumbbell' | 'bodyweight' | 'rice_bucket' | 'none' etc
    equipment = Column(String, default='bodyweight')

    difficulty = Column(String, default='beginner')  # beginner|intermediate|advanced|elite

    # block: 'strength' | 'combat' | 'conditioning' | 'mobility'
    block = Column(String, nullable=False)

    # Instructional content
    instructions = Column(ARRAY(Text), default=[])
    coaching_cues = Column(ARRAY(Text), default=[])
    common_mistakes = Column(ARRAY(Text), default=[])

    # ARISE's unique field — connects MMA moves to gym exercises
    gym_connection = Column(Text, nullable=True)

    # Media
    gif_url = Column(String, nullable=True)
    image_url = Column(String, nullable=True)

    # Default programming
    default_sets = Column(Integer, default=3)
    default_reps = Column(String, default='10')
    default_rest_seconds = Column(Integer, default=60)
    xp_reward = Column(Integer, default=30)

    created_at = Column(DateTime, server_default=func.now())

    