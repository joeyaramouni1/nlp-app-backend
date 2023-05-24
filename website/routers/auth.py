import logging
from datetime import timedelta

import rollbar
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from rollbar.contrib.fastapi import add_to as rollbar_add_to
from sqlalchemy.orm import Session

from config import config
from website.utils.db_helper import get_db
from website.utils.security import auth_handler

from ..sql_app import crud, schemas

logger = logging.getLogger(__name__)

router = APIRouter()

rollbar.init(config.ROLLBAR_TOKEN, environment=config.ENVIRONMENT)
rollbar_add_to(router)


@router.post("/users/signup/", status_code=200)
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
    response = JSONResponse({"status": "authenticated"})
    response.set_cookie(
        key=config.COOKIE_KEY,
        value=token,
        samesite=config.COOKIE_SAME_SITE,
        httponly=config.COOKIE_HTTPONLY,
        secure=config.COOKIE_SECURE,
    )
    return response


@router.post("/users/login/", status_code=200)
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
    response = JSONResponse({"status": "authenticated"})
    response.set_cookie(
        key=config.COOKIE_KEY,
        value=token,
        samesite=config.COOKIE_SAME_SITE,
        httponly=config.COOKIE_HTTPONLY,
        secure=config.COOKIE_SECURE,
    )
    return response


@router.get("/is_authenticated", response_model=bool)
def is_authenticated(_=Depends(auth_handler.authenticate_user)):
    """
    Checks if the user is authenticated.
    """
    return True


@router.get("/users/logout")
def logout_user(_=Depends(auth_handler.authenticate_user)):
    """
    Logs out the user and removes the JWT token cookie.
    """
    response = JSONResponse({"status": "not_authenticated"})
    response.set_cookie(
        key=config.COOKIE_KEY,
        value="",
        samesite=config.COOKIE_SAME_SITE,
        httponly=config.COOKIE_HTTPONLY,
        secure=config.COOKIE_SECURE,
    )
    return response
