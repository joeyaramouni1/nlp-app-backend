from fastapi import APIRouter
from rollbar.contrib.fastapi import add_to as rollbar_add_to

router = APIRouter()

rollbar_add_to(router)


@router.get("/health")
def health_check():
    return {"status": "ok"}
