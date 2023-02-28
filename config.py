import os


class Config:
    def __init__(self) -> None:
        # env
        self.ENVIRONMENT: str = os.getenv("APP_ENV", "localhost")
        # jwt
        self.JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY")
        self.JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM")
        self.JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 240
        # logger
        self.LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
        # rds
        self.USE_RDS = os.environ.get("USE_RDS")
        self.RDS_USERNAME = os.environ["RDS_USERNAME"]
        self.RDS_PASSWORD = os.environ["RDS_PASSWORD"]
        self.RDS_ENDPOINT = os.environ["RDS_ENDPOINT"]
        self.RDS_PORT = 3306
        self.RDS_DB_NAME = "auth"
        self.RDS_DATABASE_URL = (
            f"mysql://{self.RDS_USERNAME}:{self.RDS_PASSWORD}@{self.RDS_ENDPOINT}:{self.RDS_PORT}/{self.RDS_DB_NAME}"
        )
        # sqlite
        self.SQLITE_DATABSE_URL = "sqlite:///./sql_app.db"


config = Config()
