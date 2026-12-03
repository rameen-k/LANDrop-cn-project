"""
WHAT THIS FILE DOES:
This file defines the database tables as Python classes (SQLAlchemy ORM).

HOW IT WORKS:
1. Each class represents one table in PostgreSQL.
2. User creates the "users" table with columns for id, email, hashed password,
   role ("user" or "admin"), and account creation time.
3. Notice we never store plain passwords—only the bcrypt password_hash.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="user", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))