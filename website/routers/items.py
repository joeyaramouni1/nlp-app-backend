from fastapi import APIRouter, Depends, Header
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


@router.get("/api/users/{user_id}/items/")
def extract_items_for_user(user_id: int, db: Session = Depends(get_db), authorization: str = Header(None)):
    check_token_validity(authorization)
    user = db.query(models.User).filter(models.User.id == user_id).first()
    items_list = [item.to_dict() for item in user.items]
    return JSONResponse(content=items_list)
