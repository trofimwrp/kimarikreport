"""REST API для системы учёта заявок."""

from __future__ import annotations

import secrets
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import auth
import database as db

app = FastAPI(title="Система учёта заявок", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions: dict[str, str] = {}


def row_to_dict(row) -> dict:
    return dict(row)


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str
    username: str


class ApplicationCreate(BaseModel):
    client_name: str = Field(min_length=1)
    phone: str = Field(min_length=1)
    project: str = Field(min_length=1)
    comment: str = ""


class ApplicationUpdate(BaseModel):
    client_name: str = Field(min_length=1)
    phone: str = Field(min_length=1)
    project: str = Field(min_length=1)
    comment: str = ""


class StatusUpdate(BaseModel):
    status: str


def get_token(authorization: Optional[str] = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Требуется авторизация")

    token = authorization.removeprefix("Bearer ").strip()
    if token not in sessions:
        raise HTTPException(status_code=401, detail="Сессия недействительна")

    return token


def get_username(token: str = Depends(get_token)) -> str:
    return sessions[token]


@app.on_event("startup")
def startup() -> None:
    db.init_db(auth.DEFAULT_USERNAME, auth.hash_password(auth.DEFAULT_PASSWORD))


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    password_hash = auth.hash_password(payload.password)
    if not db.verify_user(payload.username, password_hash):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")

    token = secrets.token_hex(32)
    sessions[token] = payload.username
    return LoginResponse(token=token, username=payload.username)


@app.post("/api/auth/logout")
def logout(token: str = Depends(get_token)) -> dict:
    sessions.pop(token, None)
    return {"ok": True}


@app.get("/api/meta/statuses")
def get_statuses(_: str = Depends(get_username)) -> dict:
    return {"statuses": list(db.STATUSES)}


@app.get("/api/applications")
def list_applications(
    q: Optional[str] = Query(default=None),
    _: str = Depends(get_username),
) -> dict:
    rows = db.search_applications(q) if q else db.list_applications()
    return {"items": [row_to_dict(row) for row in rows], "total": len(rows)}


@app.get("/api/applications/{app_id}")
def get_application(app_id: int, _: str = Depends(get_username)) -> dict:
    row = db.get_application(app_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return row_to_dict(row)


@app.post("/api/applications", status_code=201)
def create_application(payload: ApplicationCreate, _: str = Depends(get_username)) -> dict:
    app_id = db.create_application(
        payload.client_name,
        payload.phone,
        payload.project,
        payload.comment,
    )
    row = db.get_application(app_id)
    return row_to_dict(row)


@app.put("/api/applications/{app_id}")
def update_application(
    app_id: int,
    payload: ApplicationUpdate,
    _: str = Depends(get_username),
) -> dict:
    if db.get_application(app_id) is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    db.update_application(
        app_id,
        payload.client_name,
        payload.phone,
        payload.project,
        payload.comment,
    )
    return row_to_dict(db.get_application(app_id))


@app.patch("/api/applications/{app_id}/status")
def change_status(
    app_id: int,
    payload: StatusUpdate,
    _: str = Depends(get_username),
) -> dict:
    if db.get_application(app_id) is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    try:
        updated = db.update_status(app_id, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if not updated:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    return row_to_dict(db.get_application(app_id))
