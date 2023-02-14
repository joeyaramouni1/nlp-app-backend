from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from website.routers.lingua import check_token_validity
from website.sql_app import crud, models, schemas
from website.utils.db_helper import get_db

router = APIRouter()


@router.post("/api/users/{user_id}/items/")
def create_item_for_user(
    user_id: int, item: schemas.ItemCreate, db: Session = Depends(get_db), authorization: str = Header(None)
):
    check_token_validity(authorization)
    crud.create_user_item(db=db, item=item, user_id=user_id)
    return


@router.delete("/api/users/{user_id}/items/{item_id}")
def remove_item_for_user(user_id: int, item_id: int, db: Session = Depends(get_db), authorization: str = Header(None)):
    check_token_validity(authorization)
    result = crud.remove_user_item(db=db, item_id=item_id, user_id=user_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"message": "Item deleted successfully"}


@router.get("/api/users/{user_id}/items/")
def extract_items_title_for_user(user_id: int, db: Session = Depends(get_db), authorization: str = Header(None)):
    check_token_validity(authorization)
    user = crud.get_user(db, user_id)
    items_list = [item.get_title() for item in user.items]
    return JSONResponse(content=items_list)


@router.get("/api/users/{user_id}/items/{item_id}")
def extract_item_description_for_user(user_id: int, item_id: int, db: Session = Depends(get_db), authorization: str = Header(None)):
    check_token_validity(authorization)
    item = crud.get_user_item(db, user_id, item_id)
    print(item)
    return JSONResponse(content=item.get_description())
