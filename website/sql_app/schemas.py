import re
from typing import List, Union

from pydantic import BaseModel, EmailStr, Field, validator

from config import config


class ItemBase(BaseModel):
    title: str
    description: Union[str, None] = None


class ItemCreate(ItemBase):
    pass


class Item(ItemBase):
    id: int
    owner_id: int

    class Config:
        orm_mode = True


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str
    confirm_password: str

    @validator("password")
    def validate_password_complexity(cls, value, values):  # noqa
        pattern = re.compile(r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$")
        if not pattern.match(value):
            raise ValueError(
                "Password must contain at least 8 characters, one uppercase, one lowercase, one number and one special character"  # noqa
            )
        return value

    @validator("confirm_password")
    def validate_passwords_match(cls, value, values):  # noqa
        if "password" in values and value != values["password"]:
            raise ValueError("Passwords do not match")
        return value


class UserLogin(UserBase):
    email: str
    password: str


class User(UserBase):
    id: int
    is_active: bool
    items: List[Item] = []

    class Config:
        orm_mode = True


class TokenData(BaseModel):
    token: str


class FeedbackCreate(BaseModel):
    content: str = Field(..., max_length=config.FEEDBACK_MAX_LENGTH)
