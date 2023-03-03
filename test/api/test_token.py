import datetime
import time
from datetime import timedelta

import jwt
import pytest
from fastapi import HTTPException

from config import config
from website.utils.security import auth_handler


def test_encode_token_with_default_expiration():
    data = {"username": "test_user"}
    encoded_jwt = auth_handler.encode_token(data)
    decoded_jwt = jwt.decode(encoded_jwt, config.JWT_SECRET_KEY, algorithms=config.JWT_ALGORITHM)
    assert decoded_jwt["username"] == "test_user"
    assert decoded_jwt["exp"] - datetime.datetime.utcnow().timestamp() < 900


def test_encode_token_with_custom_expiration():
    data = {"username": "test_user"}
    expires_delta = timedelta(hours=1)
    encoded_jwt = auth_handler.encode_token(data, expires_delta)
    decoded_jwt = jwt.decode(encoded_jwt, config.JWT_SECRET_KEY, algorithms=config.JWT_ALGORITHM)
    assert decoded_jwt["username"] == "test_user"
    assert decoded_jwt["exp"] - datetime.datetime.utcnow().timestamp() < 3600


def test_token_expiration():
    data = {"username": "test_user"}
    expires_delta = timedelta(seconds=2)
    encoded_jwt = auth_handler.encode_token(data, expires_delta)
    decoded_jwt = jwt.decode(encoded_jwt, config.JWT_SECRET_KEY, algorithms=config.JWT_ALGORITHM)
    assert decoded_jwt["username"] == "test_user"
    assert decoded_jwt["exp"] - datetime.datetime.utcnow().timestamp() < 2
    time.sleep(2)
    with pytest.raises(jwt.ExpiredSignatureError):
        jwt.decode(encoded_jwt, config.JWT_SECRET_KEY, algorithms=config.JWT_ALGORITHM)


# Create a test token using the SECRET
def test_token():
    payload = {"sub": "test_user"}
    token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)
    return token


def test_decode_token_valid_token():
    # Test a valid token
    token = jwt.encode({"sub": "testuser"}, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)
    user_id = auth_handler.decode_token(token)
    assert user_id == "testuser"
    # Add an assertion to check that the function has been executed successfully
    assert True


def test_decode_token_invalid_token():
    # Test an invalid token
    token = "invalidtoken"
    with pytest.raises(HTTPException) as excinfo:
        auth_handler.decode_token(token)
    assert excinfo.value.status_code == 401
    assert "Please sign in." in excinfo.value.detail


def test_decode_token_expired_token():
    # Test an expired token
    payload = {"sub": "testuser", "exp": datetime.datetime.utcnow() - datetime.timedelta(seconds=30)}
    token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)
    with pytest.raises(HTTPException) as excinfo:
        auth_handler.decode_token(token)
    assert excinfo.value.status_code == 401
    assert "Please sign in." in excinfo.value.detail
