from passlib.hash import pbkdf2_sha256
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from . import models, schemas


async def get_user(db: AsyncSession, user_id: int):
    stmt = select(models.User).where(models.User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalars().first()
    return user


async def get_user_by_email(db: AsyncSession, email: str):
    stmt = select(models.User).where(models.User.email == email)
    result = await db.execute(stmt)
    user = result.scalars().first()
    return user


async def get_users(db: AsyncSession, skip: int = 0, limit: int = 100):
    stmt = select(models.User).offset(skip).limit(limit)
    result = await db.execute(stmt)
    users = result.scalars().all()
    return users


async def create_user(db: AsyncSession, user: schemas.UserCreate):
    hashed_password = pbkdf2_sha256.hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def get_items(db: AsyncSession, skip: int = 0, limit: int = 100):
    stmt = select(models.Item).offset(skip).limit(limit)
    result = await db.execute(stmt)
    items = result.scalars().all()
    return items


async def get_user_item(db: AsyncSession, user_id: int, item_id: int):
    stmt = select(models.Item).where(models.Item.id == item_id, models.Item.owner_id == user_id)
    result = await db.execute(stmt)
    item = result.scalars().first()
    return item


async def create_user_item(db: AsyncSession, item: schemas.ItemCreate, user_id: int):
    db_item = models.Item(**item.dict(), owner_id=user_id)
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item


async def remove_user_item(db: AsyncSession, item_id: int, user_id: int):
    stmt = select(models.Item).where(models.Item.id == item_id, models.Item.owner_id == user_id)
    result = await db.execute(stmt)
    db_item = result.scalars().first()
    if db_item:
        db.delete(db_item)
        await db.commit()
        return {"message": "Item deleted successfully"}
    return {"error": "Item not found"}
