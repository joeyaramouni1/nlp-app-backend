import logging
import os

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from website.routers import auth, health, items, lingua

log_level = os.environ.get("LOG_LEVEL", "INFO")
logging.basicConfig(level=log_level, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

logger = logging.getLogger(__name__)

app = FastAPI()

# FIXME learn about security and update below
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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
