import logging

import rollbar
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from config import config
from website.routers import auth, feedback, health, items, lingua

logging.basicConfig(
    level=config.LOG_LEVEL, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)

rollbar.init(config.ROLLBAR_TOKEN, environment=config.ENVIRONMENT)

app = FastAPI()

origins = config.ALLOWED_ORIGINS.split(",")

# FIXME learn about security and update below
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Log the inclusion of each router
logger.info("Including health router...")
app.include_router(health.router)

logger.info("Including auth router...")
app.include_router(auth.router)

logger.info("Including items router...")
app.include_router(items.router)

logger.info("Including lingua router...")
app.include_router(lingua.router)

logger.info("Including feedback router...")
app.include_router(feedback.router)
