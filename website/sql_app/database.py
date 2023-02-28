import logging
import os

import pymysql
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from config import config

logger = logging.getLogger(__name__)

pymysql.install_as_MySQLdb()


if config.ENVIRONMENT == "production":
    engine = create_engine(config.RDS_DATABASE_URL, pool_size=5, max_overflow=0)
    logger.info("Connected to RDS database")
else:
    engine = create_engine(config.SQLITE_DATABSE_URL, connect_args={"check_same_thread": False})  # only for SQLite
    logger.info("Connected to SQLite database")


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
