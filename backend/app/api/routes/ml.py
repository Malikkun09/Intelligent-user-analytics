from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database.db import get_db
from backend.app.services.ml_service import MLService
from backend.app.schemas.prediction_schema import PredictionRequest, PredictionResponse, TrainingResponse
from backend.app.core.security import get_current_user
from backend.app.core.role_checker import require_any_user


router = APIRouter(prefix="/ml", tags=["Machine Learning"])


@router.post("/train", response_model=TrainingResponse)
async def train_model(
    current_user: dict = Depends(require_any_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Train the ML model.
    This endpoint triggers model training on the dataset.
    Accessible by all authenticated users.
    """
    ml_service = MLService(db)
    return await ml_service.train_model()


@router.post("/predict", response_model=PredictionResponse)
async def predict_risk(
    features: PredictionRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Predict user risk level based on activity features.
    Returns risk classification (low, medium, high) with confidence score.
    """
    ml_service = MLService(db)
    feature_dict = features.model_dump()
    return await ml_service.predict(
        user_id=current_user["user_id"],
        features=feature_dict
    )


@router.get("/predictions", response_model=list[PredictionResponse])
async def get_my_predictions(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get prediction history for current user"""
    ml_service = MLService(db)
    return await ml_service.get_prediction_history(current_user["user_id"])


@router.get("/predictions/latest", response_model=PredictionResponse)
async def get_latest_prediction(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get latest prediction for current user"""
    ml_service = MLService(db)
    prediction = await ml_service.get_latest_prediction(current_user["user_id"])
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No predictions found"
        )
    return prediction
