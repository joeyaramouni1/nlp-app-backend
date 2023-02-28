import datetime
import time
from datetime import timedelta

import jwt
import pytest
from fastapi import HTTPException

from config import config
from website.routers.auth import create_access_token
from website.utils.security import check_token_validity


def test_create_access_token_with_default_expiration():
    data = {"username": "test_user"}
    encoded_jwt = create_access_token(data)
    decoded_jwt = jwt.decode(encoded_jwt, config.JWT_SECRET_KEY, algorithms=config.JWT_ALGORITHM)
    assert decoded_jwt["username"] == "test_user"
    assert decoded_jwt["exp"] - datetime.datetime.utcnow().timestamp() < 900


def test_create_access_token_with_custom_expiration():
    data = {"username": "test_user"}
    expires_delta = timedelta(hours=1)
    encoded_jwt = create_access_token(data, expires_delta)
    decoded_jwt = jwt.decode(encoded_jwt, config.JWT_SECRET_KEY, algorithms=config.JWT_ALGORITHM)
    assert decoded_jwt["username"] == "test_user"
    assert decoded_jwt["exp"] - datetime.datetime.utcnow().timestamp() < 3600


def test_token_expiration():
    data = {"username": "test_user"}
    expires_delta = timedelta(seconds=2)
    encoded_jwt = create_access_token(data, expires_delta)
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


def test_check_token_validity_valid_token():
    # Test a valid token
    token = jwt.encode({"sub": "testuser"}, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)
    check_token_validity(token)
    # Add an assertion to check that the function has been executed successfully
    assert True


def test_check_token_validity_invalid_token():
    # Test an invalid token
    token = "invalidtoken"
    with pytest.raises(HTTPException) as excinfo:
        check_token_validity(token)
    assert excinfo.value.status_code == 401
    assert "Please sign in." in excinfo.value.detail


def test_check_token_validity_expired_token():
    # Test an expired token
    payload = {"sub": "testuser", "exp": datetime.datetime.utcnow() - datetime.timedelta(seconds=30)}
    token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)
    with pytest.raises(HTTPException) as excinfo:
        check_token_validity(token)
    assert excinfo.value.status_code == 401
    assert "Please sign in." in excinfo.value.detail
