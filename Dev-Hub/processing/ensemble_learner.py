# feature_classifier.py
import xgboost as xgb
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

class FeatureClassifier:
    def __init__(self):
        self.model = Pipeline([
            ('scaler', StandardScaler()),
            ('clf', xgb.XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                use_label_encoder=False,
                eval_metric='mlogloss',
                n_jobs=-1
            ))
        ])
    
    def build_features(self, post: dict) -> np.ndarray:
        text = post['text']
        return np.array([
            post.get('engagement_score', 0),
            post.get('author_influence', 0),
            post.get('hour_of_day', 0),
            text.count('!'),
            sum(1 for c in text if c.isupper()) / max(len(text), 1),
            text.count('🚀') + text.count('🔥') + text.count('💎'),
            text.count('📉') + text.count('💀') + text.count('🚨'),
            len(text.split()),
            post.get('coin_mention_freq', 0),
        ])
