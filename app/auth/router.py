from fastapi import APIRouter, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from app.db import get_db
from . import service
from .models import User
from .schemas import Registration, Token, UserView

router = APIRouter(tags=["Аутентификация"])
limiter = Limiter(key_func=get_remote_address)


@router.post("/auth/register", status_code=201, response_model=UserView)
def register(data: Registration, db: Session = Depends(get_db)):
    return service.register(db, data.email, data.password)


@router.post("/auth/login", response_model=Token)
@limiter.limit("5/minute")
def login(request: Request, form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return Token(access_token=service.login(db, form.username, form.password))


@router.get("/auth/me", response_model=UserView)
def profile(user: User = Depends(service.get_current_user)):
    return user


@router.get("/admin", response_model=UserView)
def admin(user: User = Depends(service.require_role("admin"))):
    return user
