# Sets up the connection to PostgreSQL using SQLAlchemy ORM
# ORM = lets us write Python classes instead of raw SQL queries

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()  # reads .env file

DATABASE_URL = os.getenv("DATABASE_URL")

# engine = the actual connection to Postgres
engine = create_engine(DATABASE_URL)

# SessionLocal = factory that creates new DB sessions per request
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base = parent class all our table models inherit from
Base = declarative_base()

# Dependency function — FastAPI calls this per request
# yield gives a session, then closes it after the request finishes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()