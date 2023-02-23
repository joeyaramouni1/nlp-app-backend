import logging
import os

import pymysql
from sqlalchemy import create_engine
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
    SQLALCHEMY_DATABASE_URL = f"mysql://{RDS_USERNAME}:{RDS_PASSWORD}@{RDS_ENDPOINT}:{RDS_PORT}/{RDS_DB_NAME}"
    engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_size=5, max_overflow=0)
    logger.info("Connected to RDS database")
else:
    SQLALCHEMY_DATABASE_URL = "sqlite:///./sql_app.db"
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})  # only for SQLite
    logger.info("Connected to SQLite database")


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
