import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler


class FeatureEngineer:
    """Feature engineering for user behavior data"""

    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}

    def fit(self, df: pd.DataFrame):
        """Fit encoders on training data"""
        # Store feature statistics
        self.feature_stats = {
            'session_duration': {
                'mean': df['session_duration'].mean(),
                'std': df['session_duration'].std(),
                'min': df['session_duration'].min(),
                'max': df['session_duration'].max()
            },
            'page_views': {
                'mean': df['page_views'].mean(),
                'std': df['page_views'].std(),
                'min': df['page_views'].min(),
                'max': df['page_views'].max()
            }
        }
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform data for ML model"""
        df = df.copy()

        # Normalize session duration (cap at 1 hour = 3600s)
        df['session_normalized'] = df['session_duration'].clip(upper=3600) / 3600

        # Page views per minute
        df['views_per_minute'] = df['page_views'] / (df['session_duration'] / 60 + 1)

        # Click density
        df['click_density'] = df['click_rate'] * df['page_views']

        # Engagement score (0-1)
        df['engagement_score'] = (
            df['session_normalized'] * 0.3 +
            (df['page_views'] / df['page_views'].max()) * 0.3 +
            df['click_rate'] * 0.4
        )

        # Drop original features
        feature_cols = ['session_normalized', 'views_per_minute', 'click_density', 'engagement_score']
        return df[feature_cols] if all(c in df.columns for c in feature_cols) else df

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fit and transform in one step"""
        self.fit(df)
        return self.transform(df)

    def prepare_single_record(self, record: dict) -> list:
        """Prepare a single record for prediction"""
        features = [
            record.get('session_duration', 0),
            record.get('page_views', 0),
            record.get('login_frequency', 0),
            record.get('click_rate', 0)
        ]
        return np.array([features])
