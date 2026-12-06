
from datetime import datetime, timedelta, timezone

import jwt

from pwdlib import PasswordHash

from app.config import settings


# Initialize Argon2 password hashing
password_hash = PasswordHash.recommended()


# Hash a password
def hash_password(password: str) -> str:

    return password_hash.hash(password)


# Verify a password
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password
    )


# Generate JWT access token
def create_access_token(
    user_id: str,
    role: str
) -> str:

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": user_id,
        "role": role,
        "iat": now,
        "exp": expires_at,
        "iss": settings.JWT_ISSUER,
        "type": "access"
    }

    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    return token
