import pytest

from main import app
from website.sql_app import models, schemas
from website.sql_app.database import SessionLocal
from website.utils.security import auth_handler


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


@pytest.fixture(scope="session", autouse=True)
def setup():
    app.dependency_overrides[auth_handler.authenticate_user] = lambda: None
    yield
    app.dependency_overrides = {}
