from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from main import app
from website.sql_app import crud, schemas
from website.utils.security import auth_handler

client = TestClient(app)


@pytest.fixture()
def new_user():
    user_data = {"email": "test@example.com", "password": "@Password1", "confirm_password": "@Password1"}
    return schemas.UserCreate(**user_data)


@pytest.fixture()
def existing_user():
    user_data = {"email": "test@example.com", "password": "@Password1"}
    return schemas.UserLogin(**user_data)


@pytest.fixture()
def new_token():
    data = {"user_name": "test_user"}
    return auth_handler.encode_token(data)


def test_create_user_valid_input(monkeypatch, new_user, new_token):
    created_user = {**new_user.dict(), **{"id": 1, "is_active": True}}
    created_user = schemas.User(**created_user)
    monkeypatch.setattr(crud, "get_user_by_email", MagicMock(return_value=False))
    monkeypatch.setattr(crud, "create_user", MagicMock(return_value=created_user))
    monkeypatch.setattr(auth_handler, "encode_token", MagicMock(return_value=new_token))
    response = client.post("/users/signup/", json=new_user.dict())
    assert response.status_code == 200
    assert response.json() == {"status": "authenticated"}


def test_create_user_invalid_input(monkeypatch, new_user, new_token):
    monkeypatch.setattr(crud, "get_user_by_email", MagicMock(return_value=True))
    monkeypatch.setattr(crud, "create_user", MagicMock(return_value=new_user))
    monkeypatch.setattr(auth_handler, "encode_token", MagicMock(return_value=new_token))
    response = client.post("/users/signup/", json=new_user.dict())
    assert response.status_code == 400
    assert response.json() == {"detail": "Email already registered"}


def test_login_user_valid_input(monkeypatch, existing_user, user_db, new_token):
    monkeypatch.setattr(crud, "get_user_by_email", MagicMock(return_value=user_db))
    monkeypatch.setattr(auth_handler, "verify_password", MagicMock(return_value=True))
    monkeypatch.setattr(auth_handler, "encode_token", MagicMock(return_value=new_token))
    response = client.post("/users/login/", json=existing_user.dict())
    assert response.status_code == 200
    assert response.json() == {"status": "authenticated"}


def test_login_user_invalid_input(monkeypatch, existing_user):
    monkeypatch.setattr(crud, "get_user_by_email", MagicMock(return_value=None))
    response = client.post("/users/login/", json=existing_user.dict())
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}
