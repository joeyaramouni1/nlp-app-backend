import os


class Config:
    def __init__(self) -> None:
        # jwt
        self.JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY")
        self.JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM")
        self.JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 240



config = Config()