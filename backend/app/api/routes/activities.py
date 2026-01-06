from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from backend.app.database.db import get_db
from backend.app.services.activity_service import ActivityService
from backend.app.schemas.activity_schema import ActivityCreate, ActivityResponse, ActivityListResponse
from backend.app.core.security import get_current_user
from backend.app.core.role_checker import require_any_user, require_analyst


router = APIRouter(prefix="/activities", tags=["Activities"])


@router.post("/", response_model=ActivityResponse)
async def create_activity(
    activity_data: ActivityCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new activity record"""
    activity_service = ActivityService(db)
    activity = await activity_service.create_activity(
        user_id=current_user["user_id"],
        **activity_data.model_dump()
    )
    return activity


@router.get("/user/{user_id}", response_model=List[ActivityResponse])
async def get_user_activities(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get activities for a specific user"""
    # Users can only view their own activities unless admin/analyst
    if current_user["role"] not in ["admin", "analyst"] and current_user["user_id"] != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot view other user's activities"
        )

    activity_service = ActivityService(db)
    return await activity_service.get_user_activities(user_id, skip=skip, limit=limit)


@router.get("/", response_model=ActivityListResponse)
async def get_all_activities(
    skip: int = 0,
    limit: int = 100,
    current_user: dict = Depends(require_analyst),
    db: AsyncSession = Depends(get_db)
):
    """Get all activities (Admin/Analyst only)"""
    activity_service = ActivityService(db)
    activities = await activity_service.get_all_activities(skip=skip, limit=limit)
    return {"activities": activities, "total": len(activities), "page": 1, "page_size": limit}
