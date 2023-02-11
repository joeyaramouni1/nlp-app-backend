import pytest

from website.sql_app import models, schemas
from website.sql_app.database import SessionLocal


@pytest.fixture
def item_db():
    item = {"title": "abc", "description": "abc"}
    return schemas.ItemCreate(**item)


@pytest.fixture
def user_db():
    user = {"id": 987, "email": "fsk@gmail.com"}
    return models.User(**user)


@pytest.fixture()
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
