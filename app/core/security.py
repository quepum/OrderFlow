from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from app.core.config import settings
from app.core.exceptions import AuthenticationError

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    """Hash a plaintext password with argon2."""
    return password_hash.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    """Check a plaintext password against its hash."""
    try:
        result = password_hash.verify(password, hashed_password)
        return result
    except UnknownHashError:
        return False

def create_access_token(subject: str | int, expires_delta: timedelta | None = None) -> str:
    """Create a signed JWT access token."""
    now = datetime.now(UTC)
    if expires_delta:
        expire = expires_delta + now
    else:
        expire = now + timedelta(minutes=settings.access_token_expire_minutes)

    payload = {"sub": str(subject), "iat": now, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)

def decode_access_token(token: str) -> dict[str, Any]:
    """Validate a JWT and return its payload."""
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm], options={"require": ["exp", "sub"]})
        return payload
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Token has expired")
    except jwt.InvalidTokenError:
        raise AuthenticationError("Invalid token")
