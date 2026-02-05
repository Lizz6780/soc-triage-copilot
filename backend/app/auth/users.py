from datetime import datetime, timezone
from app.storage.db import get_db
from app.auth.passwords import hash_password

DEMO_USERS = [
    {"username": "analyst", "password": "soc123", "role": "Tier-1"},
    {"username": "responder", "password": "soc456", "role": "Tier-2"},
    {"username": "lead", "password": "soc789", "role": "Lead"},
]

ALLOWED_ROLES = ["Tier-1", "Tier-2", "Lead"]


def seed_users():
    with get_db() as db:
        for user in DEMO_USERS:
            existing = db.execute(
                "SELECT id FROM users WHERE username = ?",
                (user["username"],)
            ).fetchone()
            if existing:
                continue
            db.execute(
                "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
                (
                    user["username"],
                    hash_password(user["password"]),
                    user["role"],
                    datetime.now(timezone.utc).isoformat(),
                )
            )


def get_user_by_username(username: str):
    with get_db() as db:
        return db.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = ?",
            (username,)
        ).fetchone()


def list_users():
    with get_db() as db:
        rows = db.execute(
            "SELECT username, role FROM users ORDER BY username"
        ).fetchall()
        return [dict(row) for row in rows]


def update_user_role(username: str, role: str):
    with get_db() as db:
        db.execute(
            "UPDATE users SET role = ? WHERE username = ?",
            (role, username)
        )
        return get_user_by_username(username)


def create_user(username: str, password: str, role: str):
    with get_db() as db:
        existing = db.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        if existing:
            return None
        db.execute(
            "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
            (
                username,
                hash_password(password),
                role,
                datetime.now(timezone.utc).isoformat(),
            )
        )
        return get_user_by_username(username)


def log_audit(actor: str, action: str, target: str, detail: str | None = None):
    with get_db() as db:
        db.execute(
            "INSERT INTO audit_log (actor, action, target, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (actor, action, target, detail, datetime.now(timezone.utc).isoformat())
        )


def list_audit_logs(limit: int = 50):
    with get_db() as db:
        rows = db.execute(
            "SELECT actor, action, target, detail, created_at FROM audit_log ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
        return [dict(row) for row in rows]

