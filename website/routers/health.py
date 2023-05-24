import rollbar
from fastapi import APIRouter
from rollbar.contrib.fastapi import add_to as rollbar_add_to

from config import config

router = APIRouter()

rollbar.init(config.ROLLBAR_TOKEN, environment=config.ENVIRONMENT)
rollbar_add_to(router)


@router.get("/health")
def health_check():
    return {"status": "ok"}
