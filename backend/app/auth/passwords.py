import base64
import hashlib
import hmac
import os


def _hash_password(password: str, salt: str) -> str:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120_000)
    return base64.b64encode(digest).decode()


def hash_password(password: str) -> str:
    salt = base64.b64encode(os.urandom(16)).decode()
    return f"{salt}${_hash_password(password, salt)}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, expected = stored.split("$", 1)
    except ValueError:
        return False
    actual = _hash_password(password, salt)
    return hmac.compare_digest(actual, expected)
