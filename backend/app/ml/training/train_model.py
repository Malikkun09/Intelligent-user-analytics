"""
ML Model Training Script
Run this to train and persist the user risk prediction model.
"""
import os
import sys
import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
from sklearn.preprocessing import LabelEncoder

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.app.core.config import settings


def load_or_generate_data():
    """Load training data or generate sample data"""
    data_path = settings.TRAINING_DATA_PATH

    if os.path.exists(data_path):
        return pd.read_csv(data_path)

    print("Generating sample training data...")

    np.random.seed(42)
    n_samples = 1000

    # Generate synthetic data
    data = {
        'session_duration': np.random.exponential(600, n_samples),  # seconds
        'page_views': np.random.poisson(20, n_samples),
        'login_frequency': np.random.poisson(3, n_samples),
        'click_rate': np.random.beta(2, 5, n_samples),
        # Risk level based on features (add some noise)
        'risk_level': []
    }

    for i in range(n_samples):
        session = data['session_duration'][i]
        views = data['page_views'][i]
        clicks = data['click_rate'][i]

        # Calculate risk
        risk_score = (
            (1 if session > 1800 else 0) * 0.3 +
            (1 if views > 30 else 0) * 0.3 +
            (1 if clicks > 0.7 else 0) * 0.4
        )

        if risk_score < 0.3:
            data['risk_level'].append('low')
        elif risk_score < 0.6:
            data['risk_level'].append('medium')
        else:
            data['risk_level'].append('high')

    df = pd.DataFrame(data)

    # Save to CSV
    os.makedirs(os.path.dirname(data_path), exist_ok=True)
    df.to_csv(data_path, index=False)
    print(f"Training data saved to {data_path}")

    return df


def train_model():
    """Main training function"""
    print("=" * 60)
    print("User Risk Prediction Model Training")
    print("=" * 60)

    # Load data
    df = load_or_generate_data()
    print(f"\nDataset shape: {df.shape}")
    print(f"Class distribution:\n{df['risk_level'].value_counts()}")

    # Prepare features
    feature_cols = ['session_duration', 'page_views', 'login_frequency', 'click_rate']
    X = df[feature_cols]
    y = df['risk_level']

    # Encode target
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )

    print(f"\nTraining set size: {len(X_train)}")
    print(f"Test set size: {len(X_test)}")

    # Train model
    print("\nTraining Random Forest classifier...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print("\n" + "=" * 60)
    print("MODEL EVALUATION")
    print("=" * 60)
    print(f"Accuracy: {accuracy:.4f}")

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    # Cross-validation
    cv_scores = cross_val_score(model, X, y_encoded, cv=5)
    print(f"\nCross-validation scores: {cv_scores}")
    print(f"Mean CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")

    # Feature importance
    print("\nFeature Importance:")
    for feature, importance in zip(feature_cols, model.feature_importances_):
        print(f"  {feature}: {importance:.4f}")

    # Save model
    model_path = settings.ML_MODEL_PATH
    os.makedirs(os.path.dirname(model_path), exist_ok=True)

    model_data = {
        'model': model,
        'label_encoder': le,
        'feature_columns': feature_cols,
        'version': '1.0.0',
        'trained_at': str(pd.Timestamp.now())
    }

    joblib.dump(model_data, model_path)
    print(f"\nModel saved to: {model_path}")
    print("=" * 60)

    return model, le


if __name__ == "__main__":
    train_model()
