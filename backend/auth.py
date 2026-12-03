"""
WHAT THIS FILE DOES:
This file handles all user authentication and access control:
- Registering new users (always as normal "user", never "admin")
- Logging in and sending a signed JWT inside an HttpOnly cookie
- Logging out and changing passwords
- Checking who is currently logged in (/api/v1/auth/me)
- Blocking non-admins from admin-only routes (403 Forbidden)

HOW IT WORKS:
1. It loads JWT_SECRET from backend/.env and stops if it is missing.
2. Passwords are scrambled with bcrypt before saving to PostgreSQL.
3. On login, it creates a JWT valid for 20 minutes and attaches it to the
   HTTP response using Set-Cookie with httponly=True and samesite="strict".
4. Protected routes call get_current_user() to read and verify that cookie.
"""

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from database import get_db
from models import User

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

JWT_SECRET = os.getenv("JWT_SECRET", "").strip()
if JWT_SECRET == "":
    raise RuntimeError("Missing JWT_SECRET in backend/.env")

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 20
COOKIE_NAME = "access_token"
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


# ---------- Input Shapes (Validated by Pydantic) ----------
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=72)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=72)


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=1, max_length=72)
    new_password: str = Field(..., min_length=6, max_length=72)


# ---------- Simple Password & JWT Helpers ----------
def hash_password(plain_password: str) -> str:
    pw_bytes = plain_password.encode("utf-8")
    if len(pw_bytes) > 72:
        raise HTTPException(status_code=400, detail="Password must be 72 bytes or less.")
    hashed = bcrypt.hashpw(pw_bytes, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    pw_bytes = plain_password.encode("utf-8")
    if len(pw_bytes) > 72:
        return False
    return bcrypt.checkpw(pw_bytes, hashed_password.encode("utf-8"))


def create_access_token(user: User) -> str:
    expire_time = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role,
        "exp": expire_time,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def seed_admin_from_env(db: Session) -> None:
    admin_email = os.getenv("ADMIN_EMAIL", "").strip()
    admin_password = os.getenv("ADMIN_PASSWORD", "").strip()
    if admin_email == "" or admin_password == "":
        return

    existing = db.query(User).filter(User.email == admin_email).first()
    if existing:
        if existing.role != "admin":
            existing.role = "admin"
            db.commit()
        return

    admin_user = User(
        email=admin_email,
        password_hash=hash_password(admin_password),
        role="admin",
    )
    db.add(admin_user)
    db.commit()


# ---------- Guards Used by Protected Routes ----------
def get_current_user(
    access_token: Optional[str] = Cookie(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not logged in. Cookie is missing.",
        )

    try:
        payload = jwt.decode(access_token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(payload.get("sub", 0))
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session token.",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found.",
        )
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access only.",
        )
    return current_user


# ---------- Auth API Routes ----------
@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == body.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered.")

    # Always create a normal "user" account (never allow self-registering as admin)
    new_user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        role="user",
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "success": True,
        "message": "User registered successfully.",
        "data": {"id": new_user.id, "email": new_user.email, "role": new_user.role},
    }


@router.post("/login", status_code=status.HTTP_200_OK)
def login(body: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong email or password.",
        )

    token = create_access_token(user)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        max_age=JWT_EXPIRE_MINUTES * 60,
        path="/",
    )

    return {
        "success": True,
        "message": "Logged in successfully.",
        "data": {"id": user.id, "email": user.email, "role": user.role},
    }


@router.post("/logout", status_code=status.HTTP_200_OK)
def logout(response: Response):
    response.delete_cookie(
        key=COOKIE_NAME,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        path="/",
    )
    return {"success": True, "message": "Logged out successfully.", "data": None}


@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    body: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(body.old_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Old password is incorrect.")

    current_user.password_hash = hash_password(body.new_password)
    db.commit()
    return {"success": True, "message": "Password changed successfully.", "data": None}


@router.get("/me", status_code=status.HTTP_200_OK)
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "success": True,
        "message": "Authenticated user.",
        "data": {"id": current_user.id, "email": current_user.email, "role": current_user.role},
    }