

# Users table — auth + profile + rank/XP system

from sqlalchemy import Column, String, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)

    rank = Column(String, default='E')
    xp = Column(Integer, default=0)
    streak = Column(Integer, default=0)
    last_workout_date = Column(DateTime, nullable=True)

    created_at = Column(DateTime, server_default=func.now())

    