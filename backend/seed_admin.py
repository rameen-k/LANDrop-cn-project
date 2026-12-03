"""
WHAT THIS FILE DOES:
This is a small helper script to create the first "admin" user in PostgreSQL.
Because normal users cannot pick "admin" during /register, we run this script
(or let main.py run it on startup) using ADMIN_EMAIL and ADMIN_PASSWORD from .env.

HOW IT WORKS:
1. It creates the database tables if they do not exist yet.
2. It reads the email and password from terminal arguments or backend/.env.
3. If the user already exists, it updates their role to "admin"; otherwise it
   inserts a brand-new admin row into the "users" table.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Allow running this file from either the root folder or inside backend/
backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))
load_dotenv(dotenv_path=backend_dir / ".env")

from auth import hash_password
from database import Base, SessionLocal, engine
from models import User


def main():
    Base.metadata.create_all(bind=engine)

    email = (sys.argv[1] if len(sys.argv) > 1 else os.getenv("ADMIN_EMAIL", "")).strip()
    password = (sys.argv[2] if len(sys.argv) > 2 else os.getenv("ADMIN_PASSWORD", "")).strip()

    if email == "" or password == "":
        print("Usage: python3 backend/seed_admin.py <admin_email> <admin_password>")
        sys.exit(1)

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if user:
            user.password_hash = hash_password(password)
            user.role = "admin"
            db.commit()
            print(f"[OK] Promoted {email} to admin.")
        else:
            new_admin = User(
                email=email,
                password_hash=hash_password(password),
                role="admin",
            )
            db.add(new_admin)
            db.commit()
            print(f"[OK] Created new admin account: {email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()