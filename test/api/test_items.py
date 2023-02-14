from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from main import app
from website.routers import items
from website.sql_app import crud

client = TestClient(app)


def test_create_item_for_user(monkeypatch, user_item):
    monkeypatch.setattr(items, "check_token_validity", MagicMock(return_value=True))
    monkeypatch.setattr(crud, "create_user_item", MagicMock(return_value=True))
    response = client.post(f"/api/users/1/items/", json=user_item.dict())
    assert response.status_code == 200


def test_remove_item_for_user(monkeypatch):
    monkeypatch.setattr(items, "check_token_validity", MagicMock(return_value=True))
    monkeypatch.setattr(crud, "remove_user_item", MagicMock(return_value=dict()))
    response = client.delete("/api/users/1/items/1")
    assert response.status_code == 200


def test_extract_items_title_for_user(monkeypatch, user_db):
    monkeypatch.setattr(items, "check_token_validity", MagicMock(return_value=True))
    monkeypatch.setattr(crud, "get_user", MagicMock(return_value=user_db))
    response = client.get("/api/users/1/items/")
    assert response.status_code == 200


def test_extract_item_description_for_user(monkeypatch, item_db):
    monkeypatch.setattr(items, "check_token_validity", MagicMock(return_value=True))
    monkeypatch.setattr(crud, "get_user_item", MagicMock(return_value=item_db))
    response = client.get("/api/users/1/items/1")
    assert response.status_code == 200
