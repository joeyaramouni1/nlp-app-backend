import logging
from typing import Optional

from fastapi import APIRouter, Depends
from rollbar.contrib.fastapi import add_to as rollbar_add_to
from sqlalchemy.orm import Session

from website.sql_app import crud, schemas
from website.utils.db_helper import get_db
from website.utils.security import auth_handler

logger = logging.getLogger(__name__)
router = APIRouter()

rollbar_add_to(router)


@router.post("/feedback")
def create_feedback(
    feedback: schemas.FeedbackCreate,
    db: Session = Depends(get_db),
    user_id: Optional[int] = Depends(auth_handler.optional_authenticate_user),
):
    logger.info(f"Receiving feedback from user with ID: {user_id if user_id else 'Anonymous'}")
    crud.create_user_feedback(db=db, feedback=feedback, user_id=user_id)
    logger.info("Feedback created successfully")
    return {"message": "Feedback submitted successfully"}
