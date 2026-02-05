from datetime import datetime, timedelta, timezone
import os
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.storage.db import get_db
from app.auth.passwords import verify_password

SECRET_KEY = os.getenv("SOC_JWT_SECRET", "dev-secret-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("SOC_JWT_EXPIRE_MIN", "30"))
REFRESH_TOKEN_EXPIRE_HOURS = int(os.getenv("SOC_JWT_REFRESH_HOURS", "168"))

security = HTTPBearer()


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "typ": "access"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=REFRESH_TOKEN_EXPIRE_HOURS)
    to_encode.update({"exp": expire, "typ": "refresh"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    if payload.get("typ") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    return payload


def require_role(allowed_roles: list[str]):
    def _guard(user=Depends(get_current_user)):
        if user.get("role") not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return user
    return _guard


def store_refresh_token(user_id: int, token: str):
    with get_db() as db:
        db.execute(
            "INSERT INTO refresh_tokens (user_id, token, expires_at) VALUES (?, ?, ?)",
            (user_id, token, datetime.now(timezone.utc).isoformat())
        )


def validate_refresh_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return None

    if payload.get("typ") != "refresh":
        return None

    username = payload.get("sub")
    if not username:
        return None

    from app.auth.users import get_user_by_username
    user = get_user_by_username(username)
    if not user:
        return None

    with get_db() as db:
        row = db.execute(
            "SELECT id FROM refresh_tokens WHERE user_id = ? AND token = ?",
            (user["id"], token)
        ).fetchone()
        if not row:
            return None

    return user


def revoke_refresh_token(token: str):
    with get_db() as db:
        db.execute("DELETE FROM refresh_tokens WHERE token = ?", (token,))
