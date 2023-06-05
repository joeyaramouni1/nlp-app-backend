from datetime import datetime, timedelta
from typing import Optional, Union

import jwt
from fastapi import HTTPException, Request
from passlib.hash import pbkdf2_sha256

from config import config


class AuthHandler:
    def get_password_hash(self, password: str) -> str:
        return pbkdf2_sha256.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return pbkdf2_sha256.verify(plain_password, hashed_password)

    def encode_token(self, data: dict, expires_delta: Union[timedelta, None] = None):
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)
        return encoded_jwt

    def decode_token(self, token: str) -> None:
        try:
            decoded = jwt.decode(token, config.JWT_SECRET_KEY, algorithms=[config.JWT_ALGORITHM])
            return decoded["sub"]
        except (jwt.DecodeError, jwt.ExpiredSignatureError):
            raise HTTPException(status_code=401, detail="Please sign in.")

    def authenticate_user(self, request: Request) -> int:
        token = request.cookies.get("access_token")
        return self.decode_token(token)

    def optional_authenticate_user(self, request: Request) -> Optional[int]:
        token = request.cookies.get("access_token")
        if token:
            return self.decode_token(token)
        else:
            return None


auth_handler = AuthHandler()
