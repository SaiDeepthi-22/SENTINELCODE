from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import get_db
from .security import decode_access_token
from . import models

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


class CurrentPrincipal:
    def __init__(self, role: str, username: str, user_id: int | None = None):
        self.role = role
        self.username = username
        self.user_id = user_id


def get_current_principal(token: str = Depends(oauth2_scheme)) -> CurrentPrincipal:
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    return CurrentPrincipal(
        role=payload.get("role", "user"),
        username=payload.get("sub"),
        user_id=payload.get("user_id"),
    )


def require_admin(principal: CurrentPrincipal = Depends(get_current_principal)) -> CurrentPrincipal:
    if principal.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin access required")
    return principal


def get_current_user(
    principal: CurrentPrincipal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> models.User:
    if principal.role != "user":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "User account required")
    user = db.query(models.User).filter(models.User.id == principal.user_id).first()
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found or deactivated")
    return user
