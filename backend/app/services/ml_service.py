import os
import json
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

from backend.app.core.config import settings
from backend.app.models.prediction import Prediction
from backend.app.repositories.prediction_repo import PredictionRepository
from backend.app.repositories.activity_repo import ActivityRepository


class MLService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.prediction_repo = PredictionRepository(db)
        self.activity_repo = ActivityRepository(db)
        self.model_version = "1.0.0"
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load existing model if exists"""
        model_path = settings.ML_MODEL_PATH
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)

    def _save_model(self, model):
        """Persist model to disk"""
        os.makedirs(os.path.dirname(settings.ML_MODEL_PATH), exist_ok=True)
        joblib.dump(model, settings.ML_MODEL_PATH)
        self.model = model

    def _get_sample_data(self) -> pd.DataFrame:
        """Generate or load training data"""
        data_path = settings.TRAINING_DATA_PATH

        if os.path.exists(data_path):
            return pd.read_csv(data_path)

        # Generate sample data for demo
        np.random.seed(42)
        n_samples = 1000

        data = {
            'session_duration': np.random.exponential(600, n_samples),  # seconds
            'page_views': np.random.poisson(20, n_samples),
            'login_frequency': np.random.poisson(3, n_samples),
            'click_rate': np.random.beta(2, 5, n_samples),
            'risk_level': np.random.choice(['low', 'medium', 'high'], n_samples,
                                          p=[0.6, 0.3, 0.1])
        }

        df = pd.DataFrame(data)
        os.makedirs(os.path.dirname(data_path), exist_ok=True)
        df.to_csv(data_path, index=False)
        return df

    async def train_model(self) -> dict:
        """Train the ML model"""
        try:
            # Load or generate data
            df = self._get_sample_data()

            # Prepare features and target
            feature_cols = ['session_duration', 'page_views', 'login_frequency', 'click_rate']
            X = df[feature_cols]
            y = df['risk_level']

            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            # Train model
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
            self.model.fit(X_train, y_train)

            # Evaluate
            y_pred = self.model.predict(X_test)
            metrics = {
                "accuracy": accuracy_score(y_test, y_pred),
                "report": classification_report(y_test, y_pred, output_dict=True)
            }

            # Save model
            self._save_model(self.model)

            return {
                "status": "success",
                "message": "Model trained successfully",
                "metrics": metrics,
                "model_version": self.model_version
            }
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Training failed: {str(e)}"
            )

    def _prepare_features(self, features: dict) -> np.ndarray:
        """Prepare features for prediction"""
        feature_order = ['session_duration', 'page_views', 'login_frequency', 'click_rate']
        return np.array([[features.get(col, 0) for col in feature_order]])

    async def predict(self, user_id: int, features: dict) -> Prediction:
        """Make prediction for a user"""
        if not self.model:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Model not trained yet. Call /ml/train first."
            )

        # Prepare features
        X = self._prepare_features(features)

        # Predict
        prediction = self.model.predict(X)[0]
        probabilities = self.model.predict_proba(X)[0]
        confidence = max(probabilities)

        # Create prediction record
        pred = Prediction(
            user_id=user_id,
            prediction_type="risk_level",
            prediction_value=prediction,
            confidence_score=confidence,
            input_features=json.dumps(features),
            model_version=self.model_version
        )

        # Save to database
        result = await self.prediction_repo.create(pred)
        return result

    async def get_prediction_history(self, user_id: int) -> list[Prediction]:
        """Get prediction history for a user"""
        return await self.prediction_repo.get_by_user(user_id)

    async def get_latest_prediction(self, user_id: int) -> Prediction:
        """Get latest prediction for a user"""
        return await self.prediction_repo.get_latest_by_user(user_id)
