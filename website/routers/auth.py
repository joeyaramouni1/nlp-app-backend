import logging
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from config import config
from website.utils.db_helper import get_db
from website.utils.security import auth_handler

from ..sql_app import crud, schemas

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/users/signup/", status_code=200, response_model=schemas.TokenData)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    db_user = crud.create_user(db=db, user=user)
    # Create a JWT token
    token = auth_handler.encode_token(
        data={"sub": db_user.id},
        expires_delta=timedelta(minutes=config.JWT_ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    logger.info(f"Created token for user {db_user.email}")
    return {"token": token}


@router.post("/users/login/", status_code=200, response_model=schemas.TokenData)
def login_user(user_login: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user_login.email)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    elif not auth_handler.verify_password(user_login.password, db_user.hashed_password):
        raise HTTPException(status_code=404, detail="Password is incorrect")
    # Create a JWT token
    token = auth_handler.encode_token(
        data={"sub": db_user.id},
        expires_delta=timedelta(minutes=config.JWT_ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    logger.info(f"Created token for user {db_user.email}")
    return {"token": token}
