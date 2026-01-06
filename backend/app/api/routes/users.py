from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database.db import get_db
from backend.app.services.user_service import UserService
from backend.app.schemas.user_schema import UserResponse, UserUpdate
from backend.app.core.security import get_current_user
from backend.app.core.role_checker import require_admin


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user"""
    db = AsyncSession
    user_service = UserService(db)
    # We need to get the actual user object
    from backend.app.repositories.user_repo import UserRepository
    async with AsyncSession() as session:
        repo = UserRepository(session)
        user = await repo.get_by_id(current_user["user_id"])
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user


@router.get("/", response_model=list[UserResponse])
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get all users (Admin only)"""
    user_service = UserService(db)
    return await user_service.get_all_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user by ID"""
    user_service = UserService(db)
    return await user_service.get_user(user_id)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Update user (Admin only)"""
    user_service = UserService(db)
    return await user_service.update_user(user_id, **user_data.model_dump(exclude_unset=True))
