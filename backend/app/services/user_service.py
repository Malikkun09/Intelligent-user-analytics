from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status

from backend.app.models.user import User
from backend.app.repositories.user_repo import UserRepository


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)

    async def get_user(self, user_id: int) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user

    async def get_all_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        return await self.user_repo.get_all(skip=skip, limit=limit)

    async def update_user(self, user_id: int, **kwargs):
        user = await self.get_user(user_id)
        await self.user_repo.update(user_id, **kwargs)
        return await self.get_user(user_id)

    async def deactivate_user(self, user_id: int):
        await self.get_user(user_id)
        await self.user_repo.update(user_id, is_active=False)
        return {"message": "User deactivated"}

    async def activate_user(self, user_id: int):
        await self.get_user(user_id)
        await self.user_repo.update(user_id, is_active=True)
        return {"message": "User activated"}
