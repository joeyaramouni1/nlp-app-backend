import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from website.sql_app.schemas import UserCreate


def test_user_create():
    user = UserCreate(email="abc@gmail.com", password="password", confirm_password="password")
    assert user.password == "password"
    assert user.confirm_password == "password"
    assert len(user.password) >= 8
    assert user.password == user.confirm_password


def test_user_create_email_not_valid():
    for email in ["abcgmail.com", "abc@gmailcom"]:
        with pytest.raises(ValidationError, match="value is not a valid email address"):
            UserCreate(email=email, password="password", confirm_password="password")


def test_user_create_password_mismatch():
    with pytest.raises(HTTPException) as exception:
        UserCreate(email="abc@gmail.com", password="password", confirm_password="notpassword")
        assert str(exception.value.detail) == "Passwords do not match"


def test_user_create_password_length():
    with pytest.raises(HTTPException) as exception:
        UserCreate(email="abc@gmail.com", password="pass", confirm_password="pass")
    assert str(exception.value.detail) == "Password must contain at least 8 characters"
