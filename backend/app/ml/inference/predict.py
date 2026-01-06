"""
ML Model Inference Module
Handles prediction requests using the trained model.
"""
import os
import sys
import joblib
import numpy as np
from typing import Dict, Tuple, Optional

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.app.core.config import settings


class RiskPredictor:
    """User risk prediction using trained ML model"""

    def __init__(self):
        self.model_data = None
        self.model = None
        self.label_encoder = None
        self.feature_columns = None
        self.load_model()

    def load_model(self):
        """Load trained model from disk"""
        model_path = settings.ML_MODEL_PATH

        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at {model_path}")

        self.model_data = joblib.load(model_path)
        self.model = self.model_data['model']
        self.label_encoder = self.model_data['label_encoder']
        self.feature_columns = self.model_data['feature_columns']

    def predict(self, features: Dict[str, float]) -> Tuple[str, float, Dict[str, float]]:
        """
        Predict risk level for a user based on activity features.

        Args:
            features: Dict containing session_duration, page_views, login_frequency, click_rate

        Returns:
            Tuple of (risk_level, confidence_score, class_probabilities)
        """
        # Prepare feature vector
        feature_vector = np.array([[
            features.get('session_duration', 0),
            features.get('page_views', 0),
            features.get('login_frequency', 0),
            features.get('click_rate', 0)
        ]])

        # Predict
        prediction = self.model.predict(feature_vector)[0]
        probabilities = self.model.predict_proba(feature_vector)[0]

        # Decode prediction
        risk_level = self.label_encoder.inverse_transform([prediction])[0]
        confidence = float(max(probabilities))

        # Get probabilities for all classes
        class_probs = {
            cls: float(prob)
            for cls, prob in zip(self.label_encoder.classes_, probabilities)
        }

        return risk_level, confidence, class_probs

    def batch_predict(self, features_list: list) -> list:
        """Predict risk for multiple records"""
        results = []
        for features in features_list:
            risk, confidence, probs = self.predict(features)
            results.append({
                'risk_level': risk,
                'confidence': confidence,
                'probabilities': probs
            })
        return results


# Singleton instance
_predictor: Optional[RiskPredictor] = None


def get_predictor() -> RiskPredictor:
    """Get or create predictor singleton"""
    global _predictor
    if _predictor is None:
        _predictor = RiskPredictor()
    return _predictor


def predict_risk(features: Dict[str, float]) -> Dict:
    """
    Convenience function for risk prediction.

    Args:
        features: Activity features dict

    Returns:
        Dict with prediction results
    """
    predictor = get_predictor()
    risk_level, confidence, class_probs = predictor.predict(features)

    return {
        'prediction': risk_level,
        'confidence': confidence,
        'probabilities': class_probs,
        'model_version': predictor.model_data.get('version', 'unknown')
    }
