"""Password hashing, login tokens and role checks."""
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from .config import get_settings
from .database import get_db
from .models import User

password_hasher = PasswordHash.recommended()  # Argon2
DUMMY_HASH = password_hasher.hash("not-a-real-password")  # keeps unknown-email logins just as slow
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def create_token(user: User) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=get_settings().access_token_minutes)
    return jwt.encode({"sub": str(user.id), "exp": expires}, get_settings().secret_key, algorithm="HS256")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    error = HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired login", {"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, get_settings().secret_key, algorithms=["HS256"], options={"require": ["exp", "sub"]})
        user = db.get(User, int(payload["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        raise error
    if user is None or not user.is_active:  # disabling an account takes effect immediately
        raise error
    return user


def require_role(*roles: str):
    """Use as a dependency: Depends(require_role("admin"))."""
    def check(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "You do not have permission to do this")
        return user
    return check
