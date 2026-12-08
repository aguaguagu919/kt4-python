import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from .models import User

passwords = CryptContext(schemes=["argon2"])
bearer = OAuth2PasswordBearer(tokenUrl="/auth/login")


def key():
    value = os.environ.get("JWT_SECRET", "")
    if len(value) < 32:
        raise RuntimeError("Set JWT_SECRET to at least 32 characters")
    return value


def register(db, email, password):
    user = User(email=str(email).casefold(), hashed_password=passwords.hash(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already registered")
    db.refresh(user)
    return user


def denied():
    return HTTPException(401, "Invalid credentials", headers={"WWW-Authenticate": "Bearer"})


def login(db, email, password):
    user = db.scalar(select(User).where(User.email == email.casefold()))
    if user is None or not passwords.verify(password, user.hashed_password):
        raise denied()
    claims = {"sub": str(user.id), "exp": datetime.now(timezone.utc) + timedelta(minutes=30)}
    return jwt.encode(claims, key(), algorithm="HS256")


def get_current_user(token: str = Depends(bearer), db: Session = Depends(get_db)):
    try:
        claims = jwt.decode(token, key(), algorithms=["HS256"], options={"require": ["exp", "sub"]})
        user = db.get(User, int(claims["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        raise denied()
    if user is None:
        raise denied()
    return user


def require_role(role):
    def check(user: User = Depends(get_current_user)):
        if user.role != role:
            raise HTTPException(403, "Forbidden")
        return user
    return check
