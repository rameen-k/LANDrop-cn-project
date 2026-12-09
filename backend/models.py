"""
WHAT THIS FILE DOES:
This file defines the database tables as Python classes (SQLAlchemy ORM).

HOW IT WORKS:
1. Each class represents one table in PostgreSQL.
2. User creates the "users" table with columns for id, email, hashed password,
   role ("user" or "admin"), and account creation time.
3. Record creates the "records" table with columns for id, name, Fernet-encrypted
   phone number, the owner's user_id (foreign key), and creation time.
4. Notice we never store plain passwords or plain phone numbers in PostgreSQL.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="user", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class Record(Base):
    __tablename__ = "records"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    encrypted_phone = Column(String(500), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))