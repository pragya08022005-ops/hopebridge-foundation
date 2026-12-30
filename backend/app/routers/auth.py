"""Administrator login. There is deliberately no public sign-up."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas, security
from ..database import get_db
from ..rate_limit import limit

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=schemas.Token, dependencies=[Depends(limit("login", 5, 300))])
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(models.User).where(models.User.email == form.username.strip().lower()))
    valid = security.password_hasher.verify(form.password, user.password_hash if user else security.DUMMY_HASH)
    if not user or not valid or not user.is_active:
        raise HTTPException(401, "Incorrect email or password")  # same message for every failure
    return {"access_token": security.create_token(user)}


@router.get("/me", response_model=schemas.UserOut)
def me(user: models.User = Depends(security.get_current_user)):
    return user
