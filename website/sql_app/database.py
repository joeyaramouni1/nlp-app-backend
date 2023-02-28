import logging
import os

import pymysql
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

logger = logging.getLogger(__name__)

pymysql.install_as_MySQLdb()


USE_RDS = os.environ.get("USE_RDS")


if os.environ.get("USE_RDS"):
    RDS_USERNAME = os.environ.get("RDS_USERNAME")
    RDS_PASSWORD = os.environ.get("RDS_PASSWORD")
    RDS_ENDPOINT = os.environ.get("RDS_ENDPOINT")
    RDS_PORT = 3306
    RDS_DB_NAME = "auth"
    SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://{RDS_USERNAME}:{RDS_PASSWORD}@{RDS_ENDPOINT}:{RDS_PORT}/{RDS_DB_NAME}"
    async_engine = create_async_engine(SQLALCHEMY_DATABASE_URL, pool_size=5, max_overflow=0)
    logger.info("Connected to RDS database")
else:
    SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./sql_app.db"
    async_engine = create_async_engine(SQLALCHEMY_DATABASE_URL, echo=True)  # only for SQLite
    logger.info("Connected to SQLite database")


async_session = sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False, autocommit=False)


Base = declarative_base()
