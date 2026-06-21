from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from app.db.database import engine

# Create the async session factory
AsyncSessionFactory = async_sessionmaker(
    engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    class_=AsyncSession
)

# Alias used by interviews.py and audio_pipeline.py
async_session_maker = AsyncSessionFactory

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency injection for database sessions."""
    async with AsyncSessionFactory() as session:
        try:
            yield session
        finally:
            await session.close()

