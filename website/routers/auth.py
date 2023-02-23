import logging
from datetime import datetime, timedelta
from typing import Union

import jwt
from fastapi import APIRouter, Depends, HTTPException
from passlib.hash import pbkdf2_sha256
from sqlalchemy.orm import Session

from website.utils.db_helper import get_db

from ..sql_app import crud, models, schemas
from ..sql_app.database import engine

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# TODO store in env variable
SECRET_KEY = "secretkey"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 100_000

models.Base.metadata.create_all(bind=engine)

router = APIRouter()


def create_access_token(data: dict, expires_delta: Union[timedelta, None] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


@router.post("/api/users/signup/", status_code=200, response_model=schemas.TokenData)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    db_user = crud.create_user(db=db, user=user)
    # Create a JWT token
    token = create_access_token(
        data={"sub": db_user.id},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    logger.debug(f"Created token for user {db_user.email}")
    return {"token": token}


@router.post("/api/users/login/", status_code=200, response_model=schemas.TokenData)
def login_user(user_login: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user_login.email)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    elif not pbkdf2_sha256.verify(user_login.password, db_user.hashed_password):
        raise HTTPException(status_code=404, detail="Password is incorrect")
    # Create a JWT token
    token = create_access_token(
        data={"sub": db_user.id},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    logger.debug(f"Created token for user {db_user.email}")
    return {"token": token}
