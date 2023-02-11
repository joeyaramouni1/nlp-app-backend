import re

import pytest
from pydantic import ValidationError

from website.sql_app.schemas import UserCreate


def test_user_create():
    user = UserCreate(email="abc@gmail.com", password="P@ssw0rd", confirm_password="P@ssw0rd")
    assert user.password == "P@ssw0rd"
    assert user.confirm_password == "P@ssw0rd"
    pattern = re.compile(r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$")
    assert pattern.match(user.password) is not None
    assert user.password == user.confirm_password


def test_user_create_email_not_valid():
    for email in ["abcgmail.com", "abc@gmailcom"]:
        with pytest.raises(ValidationError, match="value is not a valid email address"):
            UserCreate(email=email, password="P@ssw0rd", confirm_password="P@ssw0rd")


def test_user_create_password_mismatch():
    with pytest.raises(ValidationError, match="Passwords do not match"):
        UserCreate(email="abc@gmail.com", password="P@ssw0rd", confirm_password="password")


def test_user_create_password_complexity():
    with pytest.raises(
        ValidationError,
        match="Password must contain at least 8 characters, one uppercase, one lowercase, one number and one special character",  # noqa
    ):
        UserCreate(email="abc@gmail.com", password="password", confirm_password="password")
