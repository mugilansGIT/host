# price_predictor.py
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV

DIRECTION_LABELS = ['down', 'sideways', 'up']

class PriceDirectionPredictor:
    def __init__(self):
        base = GradientBoostingClassifier(
            n_estimators=300, max_depth=4,
            learning_rate=0.05, subsample=0.8
        )
        self.model = CalibratedClassifierCV(base, cv=5, method='isotonic')
    
    def build_feature_vector(self, coin_stats: dict) -> np.ndarray:
        return np.array([
            coin_stats['sentiment_pos_1h'],
            coin_stats['sentiment_pos_4h'],
            coin_stats['sentiment_pos_24h'],
            coin_stats['sentiment_neg_1h'],
            coin_stats['fomo_ratio_1h'],
            coin_stats['hype_score'],
            coin_stats['velocity'],
            coin_stats['influencer_mentions_24h'],
            coin_stats['mention_change_rate'],   # % change vs prior period
            coin_stats['reddit_post_delta'],
            coin_stats['engagement_sum_4h'],
            coin_stats['sentiment_momentum'],    # second derivative
        ])
    
    def predict(self, coin_stats: dict) -> dict:
        features = self.build_feature_vector(coin_stats).reshape(1, -1)
        direction = DIRECTION_LABELS[self.model.predict(features)[0]]
        probs = self.model.predict_proba(features)[0]
        confidence = float(np.max(probs))
        return {
            'direction': direction,
            'confidence': confidence,
            'probabilities': dict(zip(DIRECTION_LABELS, probs.tolist()))
        }