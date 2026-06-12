from sqlalchemy.ext.asyncio import AsyncSession
from app.db.base import Base
from app.db.database import engine

async def init_models() -> None:
    """Creates all tables defined in Base.metadata (Not recommended for prod, use Alembic)"""
    async with engine.begin() as conn:
        # await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

async def init_db(session: AsyncSession) -> None:
    # Tables should be created with Alembic migrations
    # But if needed, we can call init_models()
    pass
