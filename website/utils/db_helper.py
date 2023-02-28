from ..sql_app.database import async_session


async def get_async_session():
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
