from datetime import datetime
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from backend.app.core.config import settings


class Base(DeclarativeBase):
    pass


# Synchronous engine (for seed/initialization)
sync_engine = create_engine(settings.DATABASE_URL.replace("sqlite+aiosqlite", "sqlite"), echo=settings.DEBUG)
SyncSessionLocal = sessionmaker(bind=sync_engine, expire_on_commit=False)

# Asynchronous engine (for API)
async_engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)
AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> Generator[AsyncSession, None, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


def init_db():
    from backend.app.models.user import User
    from backend.app.models.role import Role
    from backend.app.models.activity import Activity
    from backend.app.models.prediction import Prediction

    Base.metadata.create_all(bind=sync_engine)
