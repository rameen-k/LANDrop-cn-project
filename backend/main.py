"""
WHAT THIS FILE DOES:
This is the main entry point of our FastAPI backend server (run on port 8000).

HOW IT WORKS:
1. It loads APP_NAME and SERVER_IP from backend/.env and stops if SERVER_IP is missing.
2. On startup, it creates all PostgreSQL tables and seeds the first admin account.
3. It sets up CORS so our Phase 2 Vue frontend (port 5173) can send cookies.
4. It catches validation errors (422 -> 400), HTTP/404 errors (401/403/404), and
   server crashes (500) so every response uses the exact same JSON format:
   {"success": true/false, "data": ..., "error": ...}
5. It provides /api/v1/health, /api/v1/whoami, /api/v1/auth/*, /api/v1/records,
   and /api/v1/admin/users.
"""

import os
import socket
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from auth import router as auth_router, seed_admin_from_env
from database import Base, SessionLocal, engine, get_db
from models import Record, User  # noqa: F401 - registers User & Record tables before create_all
from records import router as records_router

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

APP_NAME = os.getenv("APP_NAME", "CN Project API").strip()
SERVER_IP = os.getenv("SERVER_IP", "").strip()
if SERVER_IP == "":
    raise RuntimeError("Missing SERVER_IP in backend/.env")

app = FastAPI(title=APP_NAME, version="1.0.0")

# Allow Phase 2 Vue frontend (port 5173) to send HttpOnly cookies
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        f"http://{SERVER_IP}:5173",
        "http://192.168.18.10",
        "http://web.lab.local",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    error_message = "invalid input"
    errors = exc.errors()
    if len(errors) > 0:
        first = errors[0]
        field = str(first["loc"][-1]) if first.get("loc") else "field"
        msg = first.get("msg", "invalid value")
        error_message = f"{field}: {msg}"

    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "data": None,
            "error": error_message,
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "data": None,
            "error": str(exc.detail),
        },
    )


@app.exception_handler(Exception)
async def server_error_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "data": None,
            "error": "server error",
        },
    )


@app.on_event("startup")
def startup_tasks():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_admin_from_env(db)
    finally:
        db.close()


def clean_ip(raw_ip: str) -> str:
    ip = raw_ip.strip()
    if ip.startswith("::ffff:"):
        ip = ip[7:]
    return ip


app.include_router(auth_router)
app.include_router(records_router)


@app.get("/api/v1/health")
def health_check(db: Session = Depends(get_db)):
    hostname = socket.gethostname()
    db_connected = False

    try:
        db.query(User).first()
        db_connected = True
    except Exception:
        db_connected = False

    return {
        "success": db_connected,
        "data": {
            "hostname": hostname,
            "server_ip": SERVER_IP,
            "database": db_connected,
        },
        "error": None if db_connected else "database unreachable",
    }


@app.get("/api/v1/whoami_old")
def whoami(request: Request):
    client_ip = clean_ip(request.client.host) if request.client else "unknown"
    server_ip = clean_ip(request.scope["server"][0])
    is_local = client_ip in ("127.0.0.1", "::1", server_ip)

    return {
        "success": True,
        "data": {
            "client_ip": client_ip,
            "server_ip": SERVER_IP,
            "status": "local" if is_local else "remote",
        },
        "error": None,
    }

from fastapi import Request as _WhoamiReq

@app.get("/api/v1/whoami")
def whoami_proxy_check(request: _WhoamiReq):
    client_ip = request.client.host if request.client else None
    x_real_ip = request.headers.get("x-real-ip")
    x_forwarded_for = request.headers.get("x-forwarded-for")
    print(f"WHOAMI | client={client_ip} | X-Real-IP={x_real_ip} | X-Forwarded-For={x_forwarded_for}", flush=True)
    return {
        "success": True,
        "data": {
            "client_ip": client_ip,
            "server_ip": "192.168.18.20",
            "x_real_ip": x_real_ip,
            "x_forwarded_for": x_forwarded_for,
            "status": "remote",
        },
        "error": None,
    }
