from backend.app.database.db import AsyncSessionLocal, get_db

async def get_db_session():
    """Dependency for getting database session"""
    async for session in get_db():
        yield session
