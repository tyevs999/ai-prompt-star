from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from werkzeug.security import check_password_hash, generate_password_hash

DATA_DIR = Path(os.environ.get("PROMPT_STAR_DATA_DIR", Path(__file__).parent / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = Path(os.environ.get("PROMPT_STAR_DB", str(DATA_DIR / "app.db")))


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


@contextmanager
def db() -> Iterator[sqlite3.Connection]:
    conn = get_conn()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS submissions (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                goal TEXT NOT NULL,
                prompt_template TEXT NOT NULL,
                sample_input TEXT NOT NULL,
                sample_output TEXT NOT NULL,
                tips TEXT NOT NULL DEFAULT '',
                tags TEXT NOT NULL DEFAULT '',
                author_name TEXT NOT NULL DEFAULT '',
                tested_engines TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending',
                submitted_at TEXT NOT NULL,
                reviewed_at TEXT,
                user_id INTEGER,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prompt_id TEXT NOT NULL,
                helpful INTEGER NOT NULL,
                comment TEXT NOT NULL DEFAULT '',
                ts TEXT NOT NULL,
                user_id INTEGER,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS ratings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prompt_id TEXT NOT NULL,
                rating INTEGER NOT NULL,
                comment TEXT NOT NULL DEFAULT '',
                ts TEXT NOT NULL,
                user_id INTEGER,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                kind TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_feedback_prompt ON feedback(prompt_id);
            CREATE INDEX IF NOT EXISTS idx_ratings_prompt ON ratings(prompt_id);
            CREATE INDEX IF NOT EXISTS idx_submissions_status ON submissions(status);
            CREATE INDEX IF NOT EXISTS idx_events_kind ON events(kind);
            CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
            """
        )


# --- Users / auth ---

def create_user(email: str, password: str) -> dict[str, Any]:
    email = email.strip().lower()
    with db() as conn:
        # first user becomes admin for local/demo convenience
        count = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
        role = "admin" if count == 0 else "user"
        cur = conn.execute(
            "INSERT INTO users (email, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
            (email, generate_password_hash(password), role, utc_now()),
        )
        row = conn.execute("SELECT id, email, role, created_at FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)


def get_user_by_email(email: str) -> dict[str, Any] | None:
    with db() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()
        return dict(row) if row else None


def get_user_by_id(user_id: int) -> dict[str, Any] | None:
    with db() as conn:
        row = conn.execute("SELECT id, email, role, created_at FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


def verify_user(email: str, password: str) -> dict[str, Any] | None:
    user = get_user_by_email(email)
    if not user:
        return None
    if not check_password_hash(user["password_hash"], password):
        return None
    return {k: user[k] for k in ("id", "email", "role", "created_at")}


def count_users() -> int:
    with db() as conn:
        return int(conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"])


# --- Sessions ---

def create_session(user_id: int, ttl_hours: int = 24 * 14) -> str:
    import secrets
    from datetime import timedelta

    token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=ttl_hours)
    with db() as conn:
        conn.execute(
            "INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (token, user_id, now.isoformat(), expires.isoformat()),
        )
    return token


def get_session_user(token: str | None) -> dict[str, Any] | None:
    if not token:
        return None
    with db() as conn:
        row = conn.execute(
            """
            SELECT u.id, u.email, u.role, u.created_at, s.expires_at
            FROM sessions s JOIN users u ON u.id = s.user_id
            WHERE s.token = ?
            """,
            (token,),
        ).fetchone()
        if not row:
            return None
        if row["expires_at"] <= utc_now():
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
            return None
        return {"id": row["id"], "email": row["email"], "role": row["role"], "created_at": row["created_at"]}


def delete_session(token: str | None) -> None:
    if not token:
        return
    with db() as conn:
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))


# --- Submissions ---

def create_submission(data: dict[str, Any]) -> None:
    with db() as conn:
        conn.execute(
            """
            INSERT INTO submissions (id,title,category,goal,prompt_template,sample_input,sample_output,tips,tags,author_name,tested_engines,status,submitted_at,reviewed_at,user_id)
            VALUES (:id,:title,:category,:goal,:prompt_template,:sample_input,:sample_output,:tips,:tags,:author_name,:tested_engines,:status,:submitted_at,:reviewed_at,:user_id)
            """,
            data,
        )


def list_submissions(limit: int = 200) -> list[dict[str, Any]]:
    with db() as conn:
        rows = conn.execute("SELECT * FROM submissions ORDER BY submitted_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]


def update_submission_status(submission_id: str, status: str) -> bool:
    with db() as conn:
        cur = conn.execute(
            "UPDATE submissions SET status = ?, reviewed_at = ? WHERE id = ?",
            (status, utc_now(), submission_id),
        )
        return cur.rowcount > 0


# --- Feedback / ratings ---

def add_feedback(prompt_id: str, helpful: bool, comment: str, user_id: int | None) -> None:
    with db() as conn:
        conn.execute(
            "INSERT INTO feedback (prompt_id, helpful, comment, ts, user_id) VALUES (?, ?, ?, ?, ?)",
            (prompt_id, 1 if helpful else 0, comment, utc_now(), user_id),
        )


def add_rating(prompt_id: str, rating: int, comment: str, user_id: int | None) -> None:
    with db() as conn:
        conn.execute(
            "INSERT INTO ratings (prompt_id, rating, comment, ts, user_id) VALUES (?, ?, ?, ?, ?)",
            (prompt_id, rating, comment, utc_now(), user_id),
        )


def get_rating_summary(prompt_id: str) -> tuple[float | None, int]:
    with db() as conn:
        row = conn.execute(
            "SELECT AVG(rating) AS avg_rating, COUNT(*) AS c FROM ratings WHERE prompt_id = ?",
            (prompt_id,),
        ).fetchone()
        if not row or row["c"] == 0:
            return None, 0
        return round(float(row["avg_rating"]), 2), int(row["c"])


# --- Events / stats ---

def log_event(kind: str, payload: dict[str, Any]) -> None:
    with db() as conn:
        conn.execute(
            "INSERT INTO events (ts, kind, payload_json) VALUES (?, ?, ?)",
            (utc_now(), kind, json.dumps(payload, ensure_ascii=False)),
        )


def get_stats() -> dict[str, Any]:
    with db() as conn:
        def one(q: str) -> int:
            return int(conn.execute(q).fetchone()["c"])
        return {
            "feedback_count": one("SELECT COUNT(*) AS c FROM feedback"),
            "ratings_count": one("SELECT COUNT(*) AS c FROM ratings"),
            "submissions_count": one("SELECT COUNT(*) AS c FROM submissions"),
            "events_count": one("SELECT COUNT(*) AS c FROM events"),
            "users_count": one("SELECT COUNT(*) AS c FROM users"),
        }


def get_recent_events(limit: int = 20) -> list[dict[str, Any]]:
    with db() as conn:
        rows = conn.execute("SELECT ts, kind, payload_json FROM events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        out = []
        for r in rows:
            try:
                payload = json.loads(r["payload_json"])
            except Exception:
                payload = {"raw": r["payload_json"]}
            out.append({"ts": r["ts"], "kind": r["kind"], "payload": payload})
        return out


def get_top_views(limit: int = 10) -> list[dict[str, Any]]:
    with db() as conn:
        rows = conn.execute("SELECT payload_json FROM events WHERE kind = 'view_prompt' ORDER BY id DESC LIMIT 2000").fetchall()
    counts: dict[str, int] = {}
    for r in rows:
        try:
            payload = json.loads(r["payload_json"])
        except Exception:
            continue
        pid = payload.get("prompt_id")
        if isinstance(pid, str) and pid:
            counts[pid] = counts.get(pid, 0) + 1
    top = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:limit]
    return [{"prompt_id": pid, "count": count} for pid, count in top]
