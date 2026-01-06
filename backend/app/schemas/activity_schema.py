from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ActivityCreate(BaseModel):
    activity_type: str = Field(..., max_length=50)
    activity_data: Optional[str] = None
    session_duration: Optional[int] = None
    page_views: Optional[int] = 0
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class ActivityResponse(BaseModel):
    id: int
    user_id: int
    activity_type: str
    activity_data: Optional[str]
    session_duration: Optional[int]
    page_views: int
    ip_address: Optional[str]
    user_agent: Optional[str]
    risk_score: float
    created_at: datetime

    class Config:
        from_attributes = True


class ActivityListResponse(BaseModel):
    activities: list[ActivityResponse]
    total: int
    page: int
    page_size: int
