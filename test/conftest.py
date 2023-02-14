import pytest

from website.sql_app import models, schemas
from website.sql_app.database import SessionLocal


@pytest.fixture
def user_item():
    user_item = {"title": "abc", "description": "abc"}
    return schemas.ItemCreate(**user_item)


@pytest.fixture
def item_db():
    item = {"id": 102, "title": "abc", "description": "abc"}
    return models.Item(**item)


@pytest.fixture
def user_db():
    user = {"id": 895, "email": "az@gmail.com", "items": []}
    return models.User(**user)


@pytest.fixture()
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
