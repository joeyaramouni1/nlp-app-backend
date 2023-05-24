import logging

import rollbar
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from rollbar.contrib.fastapi import add_to as rollbar_add_to
from sqlalchemy.orm import Session

from config import config
from website.sql_app import crud, schemas
from website.utils.db_helper import get_db
from website.utils.security import auth_handler

logger = logging.getLogger(__name__)
router = APIRouter()

rollbar.init(config.ROLLBAR_TOKEN, environment=config.ENVIRONMENT)
rollbar_add_to(router)


@router.post("/users/items/")
def create_item_for_user(
    item: schemas.ItemCreate, db: Session = Depends(get_db), user_id: int = Depends(auth_handler.authenticate_user)
):
    logger.info(f"Creating item for user with ID: {user_id}")
    crud.create_user_item(db=db, item=item, user_id=user_id)
    logger.info("Item created successfully")
    return {"message": "Item created successfully"}


@router.delete("/users/items/{item_id}")
def remove_item_for_user(
    item_id: int, db: Session = Depends(get_db), user_id: int = Depends(auth_handler.authenticate_user)
):
    logger.info(f"Removing item with ID: {item_id} for user with ID: {user_id}")
    result = crud.remove_user_item(db=db, item_id=item_id, user_id=user_id)
    if "error" in result:
        logger.error(f"Error occurred while deleting item: {result['error']}")
        raise HTTPException(status_code=404, detail=result["error"])
    logger.info("Item deleted successfully")
    return {"message": "Item deleted successfully"}


@router.get("/users/items/")
def extract_items_title_for_user(db: Session = Depends(get_db), user_id: int = Depends(auth_handler.authenticate_user)):
    logger.info(f"Extracting items' titles for user with ID: {user_id}")
    user = crud.get_user(db, user_id)
    items_list = [item.get_title() for item in user.items]
    return JSONResponse(content=items_list)


@router.get("/users/items/{item_id}")
def extract_item_description_for_user(
    item_id: int, db: Session = Depends(get_db), user_id: int = Depends(auth_handler.authenticate_user)
):
    logger.info(f"Extracting description for item with ID: {item_id} for user with ID: {user_id}")
    item = crud.get_user_item(db, user_id, item_id)
    return JSONResponse(content=item.get_description())
