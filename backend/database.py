"""
WHAT THIS FILE DOES:
This file connects our FastAPI backend to the PostgreSQL 16 database.

HOW IT WORKS:
1. It loads secret settings from the local backend/.env file.
2. It checks that DATABASE_URL is present; if it is missing, the program
   stops immediately with a clear error instead of using hardcoded passwords.
3. It sets up SQLAlchemy (engine, SessionLocal, and Base) so our routes
   can safely read and write rows in PostgreSQL without writing raw SQL.
4. get_db() opens a database session for each request and closes it when done.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if DATABASE_URL == "":
    raise RuntimeError("Missing DATABASE_URL in backend/.env")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()