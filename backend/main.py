"""
WHAT THIS FILE DOES:
This is the main entry point of our FastAPI backend server (run on port 8000).

HOW IT WORKS:
1. It loads SERVER_IP from backend/.env and stops if it is missing.
2. On startup, it creates all PostgreSQL tables and seeds the first admin account.
3. It sets up CORS so our Phase 2 Vue frontend can send cookies to FastAPI.
4. It converts validation errors (422 -> 400), HTTP errors (401/403/404), and
   server crashes (500) into one consistent JSON format:
   {"success": false, "data": null, "error": "..."}
5. It provides GET /api/v1/whoami to tell if the client is "local" or "remote".
"""

import os
import socket
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from auth import router as auth_router, seed_admin_from_env
from database import Base, SessionLocal, engine
import models  # noqa: F401 - loads database table classes before create_all

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

SERVER_IP = os.getenv("SERVER_IP", "").strip()
if SERVER_IP == "":
    raise RuntimeError("Missing SERVER_IP in backend/.env")

app = FastAPI(title="LANDrop CN Project API", version="1.0.0")

# Allow Phase 2 Vue frontend (port 5173) to talk to FastAPI with cookies
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        f"http://{SERVER_IP}:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Turn FastAPI's default 422 input errors into 400 with our standard JSON envelope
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


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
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
    if "%" in ip:
        ip = ip.split("%")[0]
    if ip.startswith("::ffff:"):
        ip = ip[7:]
    return ip


def get_all_server_ips() -> list:
    my_ips = ["127.0.0.1", "::1", clean_ip(SERVER_IP)]

    # Loop through all IP addresses assigned to this laptop's hostname
    try:
        host_entries = socket.getaddrinfo(socket.gethostname(), None)
        for entry in host_entries:
            ip = clean_ip(entry[4][0])
            if ip not in my_ips:
                my_ips.append(ip)
    except OSError:
        pass

    # Also grab the active network card's IP using getsockname()
    try:
        temp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        temp_sock.connect(("8.8.8.8", 80))
        lan_ip = clean_ip(temp_sock.getsockname()[0])
        temp_sock.close()
        if lan_ip not in my_ips:
            my_ips.append(lan_ip)
    except OSError:
        pass

    return my_ips


app.include_router(auth_router)


@app.get("/api/v1/whoami")
def whoami(request: Request):
    direct_ip = clean_ip(request.client.host) if request.client else "unknown"
    client_ip = direct_ip

    # Behind Nginx in Phase 2, Nginx connects from 127.0.0.1 or ::1 and puts
    # the real user's IP inside X-Forwarded-For or X-Real-IP.
    if direct_ip in ("127.0.0.1", "::1"):
        forwarded_for = request.headers.get("x-forwarded-for", "").strip()
        real_ip = request.headers.get("x-real-ip", "").strip()
        if forwarded_for != "":
            client_ip = clean_ip(forwarded_for.split(",")[0])
        elif real_ip != "":
            client_ip = clean_ip(real_ip)

    if client_ip in get_all_server_ips():
        origin_status = "local"
    else:
        origin_status = "remote"

    return {
        "success": True,
        "data": {
            "client_ip": client_ip,
            "server_ip": SERVER_IP,
            "status": origin_status,
        },
        "error": None,
    }