"""Hachage des mots de passe, jetons JWT et codes 2FA."""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode()[:72], bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode()[:72], hashed.encode())


def create_token(user_id: int, scope: str, minutes: int) -> str:
    """scope = 'pre_2fa' (mot de passe validé) ou 'access' (2FA validé)."""
    payload = {
        "sub": str(user_id),
        "scope": scope,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=minutes),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])


def generate_otp() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_otp(code: str) -> str:
    return hashlib.sha256((code + settings.secret_key).encode()).hexdigest()


def check_otp(code: str, hashed: str) -> bool:
    return hmac.compare_digest(hash_otp(code), hashed)
