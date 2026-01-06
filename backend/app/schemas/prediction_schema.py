from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PredictionRequest(BaseModel):
    session_duration: int = Field(..., description="Session duration in seconds")
    page_views: int = Field(..., description="Number of page views")
    login_frequency: int = Field(..., description="Login frequency per day")
    click_rate: float = Field(..., description="Click rate (0-1)")


class PredictionResponse(BaseModel):
    id: int
    user_id: int
    prediction_type: str
    prediction_value: str
    confidence_score: float
    model_version: str
    created_at: datetime

    class Config:
        from_attributes = True


class TrainingResponse(BaseModel):
    status: str
    message: str
    metrics: dict
    model_version: str
