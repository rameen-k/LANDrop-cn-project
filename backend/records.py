import os
from pathlib import Path
from typing import Optional

from cryptography.fernet import Fernet
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from auth import get_current_user, require_admin
from database import get_db
from models import Record, User

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

FERNET_KEY = os.getenv("FERNET_KEY", "").strip()
if FERNET_KEY == "":
    raise RuntimeError("Missing FERNET_KEY in backend/.env")

cipher = Fernet(FERNET_KEY.encode("utf-8"))
router = APIRouter(prefix="/api/v1", tags=["Records & Admin"])


# ---------- Fernet Encryption Helpers ----------
def encrypt_phone(plain_phone: str) -> str:
    return cipher.encrypt(plain_phone.encode("utf-8")).decode("utf-8")


def decrypt_phone(encrypted_phone: str) -> str:
    return cipher.decrypt(encrypted_phone.encode("utf-8")).decode("utf-8")


def format_record(record: Record) -> dict:
    return {
        "id": record.id,
        "name": record.name,
        "phone": decrypt_phone(record.encrypted_phone),
        "user_id": record.user_id,
    }


# ---------- Pydantic Input Schemas ----------
class RecordCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    phone: str = Field(..., min_length=3, max_length=30)


class RecordUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    phone: Optional[str] = Field(default=None, min_length=3, max_length=30)


# ---------- /api/v1/records Routes ----------
@router.get("/records", status_code=status.HTTP_200_OK)
def list_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role == "admin":
        rows = db.query(Record).order_by(Record.id.asc()).all()
    else:
        rows = (
            db.query(Record)
            .filter(Record.user_id == current_user.id)
            .order_by(Record.id.asc())
            .all()
        )

    return {
        "success": True,
        "data": [format_record(r) for r in rows],
        "error": None,
    }


@router.post("/records", status_code=status.HTTP_201_CREATED)
def create_record(
    body: RecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_record = Record(
        name=body.name.strip(),
        encrypted_phone=encrypt_phone(body.phone.strip()),
        user_id=current_user.id,
    )
    db.add(new_record)
    db.commit()
    db.refresh(new_record)

    return {
        "success": True,
        "data": format_record(new_record),
        "error": None,
    }


@router.patch("/records/{record_id}", status_code=status.HTTP_200_OK)
def update_record(
    record_id: int,
    body: RecordUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.query(Record).filter(Record.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="record not found")

    if current_user.role != "admin" and record.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="not allowed to edit this record")

    if body.name is not None:
        record.name = body.name.strip()
    if body.phone is not None:
        record.encrypted_phone = encrypt_phone(body.phone.strip())

    db.commit()
    db.refresh(record)

    return {
        "success": True,
        "data": format_record(record),
        "error": None,
    }


@router.delete("/records/{record_id}", status_code=status.HTTP_200_OK)
def delete_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.query(Record).filter(Record.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="record not found")

    if current_user.role != "admin" and record.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="not allowed to delete this record")

    db.delete(record)
    db.commit()

    return {
        "success": True,
        "data": {"deleted_id": record_id},
        "error": None,
    }


# ---------- Admin-Only Route ----------
@router.get("/admin/users", status_code=status.HTTP_200_OK)
def list_all_users(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.id.asc()).all()
    return {
        "success": True,
        "data": [{"id": u.id, "email": u.email, "role": u.role} for u in users],
        "error": None,
    }