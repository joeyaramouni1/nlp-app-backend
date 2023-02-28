import jwt
from fastapi import Header, HTTPException

from config import config


def check_token_validity(authorization: str = Header(None)) -> None:
    try:
        jwt.decode(authorization, config.JWT_SECRET_KEY, algorithms=[config.JWT_ALGORITHM])
    except (jwt.DecodeError, jwt.ExpiredSignatureError):
        raise HTTPException(status_code=401, detail="Please sign in.")
