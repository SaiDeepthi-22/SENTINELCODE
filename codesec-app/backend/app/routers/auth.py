from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..security import hash_password, verify_password, create_access_token
from ..config import ADMIN_USERNAME, ADMIN_PASSWORD

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def signup(payload: schemas.SignupRequest, db: Session = Depends(get_db)):
    if payload.username.strip().lower() == ADMIN_USERNAME.lower():
        raise HTTPException(400, "This username is reserved.")
    existing = db.query(models.User).filter(
        (models.User.username == payload.username) | (models.User.email == payload.email)
    ).first()
    if existing:
        raise HTTPException(400, "Username or email already registered.")

    user = models.User(
        username=payload.username.strip(),
        email=str(payload.email).strip().lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name or "",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=schemas.TokenResponse)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    # --- Hardcoded Admin login -------------------------------------------
    if payload.username == ADMIN_USERNAME and payload.password == ADMIN_PASSWORD:
        token = create_access_token({"sub": ADMIN_USERNAME, "role": "admin", "user_id": None})
        return schemas.TokenResponse(access_token=token, role="admin", username=ADMIN_USERNAME)

    # --- Regular user login -----------------------------------------------
    user = db.query(models.User).filter(models.User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid username or password.")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This account has been deactivated.")

    token = create_access_token({"sub": user.username, "role": "user", "user_id": user.id})
    return schemas.TokenResponse(access_token=token, role="user", username=user.username, user_id=user.id)
