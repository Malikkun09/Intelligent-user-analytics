import os
from typing import List
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    PROJECT_NAME: str = "Intelligent User Behavior Analytics API"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./intelligent_user_analytics.db"

    # JWT
    SECRET_KEY: str = "your-super-secret-jwt-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # ML
    ML_MODEL_PATH: str = "backend/app/ml/models/user_risk_model.pkl"
    TRAINING_DATA_PATH: str = "backend/app/ml/datasets/user_activity.csv"

    # Roles
    class Config:
        env_file = ".env"


settings = Settings()
