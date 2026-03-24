# hype_calculator.py
import numpy as np
from collections import deque
from datetime import datetime, timedelta

class HypeCalculator:
    def __init__(self, window_hours=24, baseline_days=7):
        self.window_hours = window_hours
        self.baseline_days = baseline_days
    
    def compute_hype_score(self, coin: str, db) -> dict:
        now = datetime.utcnow()
        window_start = now - timedelta(hours=self.window_hours)
        baseline_start = now - timedelta(days=self.baseline_days)
        
        # Current window stats
        current = db.query(coin, since=window_start)
        baseline = db.query(coin, since=baseline_start, until=window_start)
        
        # Velocity: mentions per hour vs baseline
        current_rate = len(current) / self.window_hours
        baseline_rate = len(baseline) / (self.baseline_days * 24)
        velocity = current_rate / max(baseline_rate, 1)
        
        # Sentiment delta
        current_pos = np.mean([p['sentiment_score'] for p in current])
        
        # Engagement amplification
        total_engagement = sum(p['engagement_score'] for p in current)
        engagement_amp = np.log1p(total_engagement) / 10
        
        # Influencer boost (followers > 100k)
        influencer_posts = [p for p in current if p['author_followers'] > 100000]
        influencer_boost = len(influencer_posts) * 0.1
        
        hype_score = min(100, (
            velocity * 30 +
            current_pos * 25 +
            engagement_amp * 25 +
            influencer_boost * 20
        ))
        
        return {
            'coin': coin, 'hype_score': hype_score,
            'velocity': velocity, 'sentiment_mean': current_pos,
            'total_mentions': len(current),
            'influencer_mentions': len(influencer_posts)
        }
