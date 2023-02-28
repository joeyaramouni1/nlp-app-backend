import logging

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from website.routers.lingua import check_token_validity
from website.sql_app import crud, schemas
from website.utils.db_helper import get_async_session

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/users/{user_id}/items/")
async def create_item_for_user(
    user_id: int,
    item: schemas.ItemCreate,
    db: AsyncSession = Depends(get_async_session),
    authorization: str = Header(None),
):
    check_token_validity(authorization)
    logger.info(f"Creating item for user with ID: {user_id}")
    await crud.create_user_item(db=db, item=item, user_id=user_id)
    logger.info("Item created successfully")
    return


@router.delete("/users/{user_id}/items/{item_id}")
async def remove_item_for_user(
    user_id: int, item_id: int, db: AsyncSession = Depends(get_async_session), authorization: str = Header(None)
):
    check_token_validity(authorization)
    logger.info(f"Removing item with ID: {item_id} for user with ID: {user_id}")
    result = await crud.remove_user_item(db=db, item_id=item_id, user_id=user_id)
    if "error" in result:
        logger.error(f"Error occurred while deleting item: {result['error']}")
        raise HTTPException(status_code=404, detail=result["error"])
    logger.info("Item deleted successfully")
    return {"message": "Item deleted successfully"}


@router.get("/users/{user_id}/items/")
async def extract_items_title_for_user(
    user_id: int, db: AsyncSession = Depends(get_async_session), authorization: str = Header(None)
):
    check_token_validity(authorization)
    logger.info(f"Extracting items' titles for user with ID: {user_id}")
    user = await crud.get_user(db, user_id)
    items_list = [item.get_title() for item in user.items]
    return JSONResponse(content=items_list)


@router.get("/users/{user_id}/items/{item_id}")
async def extract_item_description_for_user(
    user_id: int, item_id: int, db: AsyncSession = Depends(get_async_session), authorization: str = Header(None)
):
    check_token_validity(authorization)
    logger.info(f"Extracting description for item with ID: {item_id} for user with ID: {user_id}")
    item = await crud.get_user_item(db, user_id, item_id)
    return JSONResponse(content=item.get_description())
