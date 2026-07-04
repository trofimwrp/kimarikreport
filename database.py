"""Слой доступа к данным SQLite для системы учёта заявок."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent / "applications.db"

STATUSES = (
    "Новая",
    "В обработке",
    "Назначена встреча",
    "Договор заключен",
    "Отказ",
)


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(default_username: str, default_password_hash: str) -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                project TEXT NOT NULL,
                comment TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Новая',
                created_at TEXT NOT NULL
            );
            """
        )
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ?", (default_username,)
        ).fetchone()
        if existing is None:
            conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (default_username, default_password_hash),
            )


def verify_user(username: str, password_hash: str) -> bool:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id FROM users WHERE username = ? AND password_hash = ?",
            (username, password_hash),
        ).fetchone()
        return row is not None


def create_application(
    client_name: str,
    phone: str,
    project: str,
    comment: str = "",
    status: str = "Новая",
) -> int:
    if status not in STATUSES:
        raise ValueError(f"Недопустимый статус: {status}")

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO applications (client_name, phone, project, comment, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (client_name.strip(), phone.strip(), project.strip(), comment.strip(), status, created_at),
        )
        return cursor.lastrowid


def list_applications() -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM applications ORDER BY created_at DESC, id DESC"
        ).fetchall()


def get_application(app_id: int) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM applications WHERE id = ?", (app_id,)
        ).fetchone()


def search_applications(query: str) -> list[sqlite3.Row]:
    pattern = f"%{query.strip()}%"
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT * FROM applications
            WHERE client_name LIKE ?
               OR phone LIKE ?
               OR project LIKE ?
               OR comment LIKE ?
            ORDER BY created_at DESC, id DESC
            """,
            (pattern, pattern, pattern, pattern),
        ).fetchall()


def update_application(
    app_id: int,
    client_name: str,
    phone: str,
    project: str,
    comment: str,
) -> bool:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE applications
            SET client_name = ?, phone = ?, project = ?, comment = ?
            WHERE id = ?
            """,
            (client_name.strip(), phone.strip(), project.strip(), comment.strip(), app_id),
        )
        return cursor.rowcount > 0


def update_status(app_id: int, status: str) -> bool:
    if status not in STATUSES:
        raise ValueError(f"Недопустимый статус: {status}")

    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE applications SET status = ? WHERE id = ?",
            (status, app_id),
        )
        return cursor.rowcount > 0
