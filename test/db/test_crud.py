import pytest
from passlib.hash import pbkdf2_sha256
from sqlalchemy.orm import Session

from website.sql_app import crud, models, schemas


@pytest.fixture
def user_create():
    user_create = {"email": "abc@example.com", "password": "P@ssw0rd", "confirm_password": "P@ssw0rd"}
    return schemas.UserCreate(**user_create)


def test_get_user(db: Session, user_db):
    db.add(user_db)
    db.commit()
    assert crud.get_user(db, user_db.id) == user_db
    db.delete(user_db)
    db.commit()


def test_get_user_not_found(db: Session):
    assert crud.get_user(db, 100) is None


def test_get_user_with_invalid_email(db: Session):
    assert crud.get_user(db, "not_a_valid_id") is None


def test_get_user_by_email(db: Session, user_db):
    db.add(user_db)
    db.commit()
    assert crud.get_user_by_email(db, user_db.email) == user_db
    db.delete(user_db)
    db.commit()


def test_get_user_by_email_not_found(db: Session):
    assert crud.get_user_by_email(db, "not_a_valid_email@gmail.com") is None


def test_get_user_by_email_with_invalid_email(db: Session):
    assert crud.get_user_by_email(db, "not_a_valid_email@gmail.com") is None


def test_create_user(db: Session, user_create):
    db_user = crud.create_user(db, user_create)
    assert pbkdf2_sha256.verify(user_create.password, db_user.hashed_password)
    assert db_user.email == user_create.email
    db_user_from_db = db.query(models.User).filter(models.User.email == user_create.email).first()
    assert db_user_from_db == db_user
    db.delete(db_user)
    db.commit()


def test_create_user_item(db: Session, user_db, user_item):
    # create user
    db.add(user_db)
    db.commit()
    # add item
    db_item = crud.create_user_item(db, user_item, user_db.id)
    db_user_from_db = db.query(models.User).filter(models.User.email == user_db.email).first()
    db_item_from_db = db_user_from_db.items[0]
    assert db_item == db_item_from_db
    assert db_item.title == db_item_from_db.title
    assert db_item.description == db_item_from_db.description
    db.delete(user_db)
    db.commit()


def test_get_user_item(db: Session, user_db, user_item):
    # create user
    db.add(user_db)
    db.commit()
    # add item
    db_item = crud.create_user_item(db, user_item, user_db.id)
    get_db_item = crud.get_user_item(db, user_db.id, db_item.id)
    assert db_item == get_db_item
    db.delete(user_db)
    db.commit()


def test_remove_user_item(db: Session, user_db, user_item):
    # create user
    db.add(user_db)
    db.commit()
    # add item
    db_item = crud.create_user_item(db, user_item, user_db.id)
    # remove item
    crud.remove_user_item(db, db_item.id, user_db.id)
    # check that the item is removed from the database
    db_item_from_db = db.query(models.Item).filter(models.Item.id == db_item.id).first()
    assert db_item_from_db is None
    db.delete(user_db)
    db.commit()


def test_create_user_feedback(db: Session, user_db):
    # prepare data
    feedback_data = {"content": "Test feedback content"}
    feedback_create = schemas.FeedbackCreate(**feedback_data)
    # execute function
    created_feedback = crud.create_user_feedback(db, feedback_create, user_id=user_db.id)
    # check the data
    assert created_feedback.content == feedback_data["content"]
    assert created_feedback.user_id == user_db.id
    # clean up: remove the created feedback from the database
    db.delete(created_feedback)
    db.commit()
