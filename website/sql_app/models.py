from sqlalchemy import TEXT, Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .database import Base, engine


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    hashed_password = Column(String(255))
    is_active = Column(Boolean, default=True)

    items = relationship("Item", back_populates="owner")


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), index=True)
    description = Column(TEXT(length=64_000), index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="items")

    def get_title(self):
        return {"id": self.id, "title": self.title, "owner_id": self.owner_id}

    def get_description(self):
        return {"id": self.id, "title": self.title, "description": self.description, "owner_id": self.owner_id}


Base.metadata.create_all(bind=engine)
