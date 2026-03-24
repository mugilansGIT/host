import sys
import os
import json
import sqlite3
from datetime import datetime, timedelta

# Add project root to path to import models
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    from models.sentiment_model import MemeCoinSentimentModel
    from models.hype_calculator import HypeCalculator
    from models.price_predictor import PriceDirectionPredictor
    from models.anomaly_detector import detect_spike
except ImportError as e:
    print(json.dumps({"error": f"Model import failed: {str(e)}"}))
    sys.exit(1)

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'memecoin.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

class BridgeDB:
    """Mock DB object for HypeCalculator if it expects a specific interface"""
    def query(self, coin, since=None, until=None):
        conn = get_db_connection()
        coin_upper = coin.upper()
        
        # Aggregate from all platforms
        all_posts = []
        platforms = [
            ("reddit_posts", "created_at", "score", "num_comments"),
            ("tweets", "collected_at", "like_count", "retweet_count"),
            ("telegram_messages", "date", "views", "forwards")
        ]
        
        for table, ts_col, like_col, share_col in platforms:
            try:
                query = f"SELECT {ts_col} as ts, {like_col} as l, {share_col} as s FROM {table} WHERE coin_mentioned = ?"
                params = [coin_upper]
                if since:
                    query += f" AND {ts_col} >= ?"
                    params.append(since.isoformat())
                if until:
                    query += f" AND {ts_col} < ?"
                    params.append(until.isoformat())
                
                rows = conn.execute(query, params).fetchall()
                for r in rows:
                    all_posts.append({
                        'sentiment_score': 0.5, # Mid neutral default
                        'engagement_score': (r['l'] + r['s']) / 10 if r['l'] is not None else 1.0,
                        'author_followers': 0,
                        'ts': r['ts']
                    })
            except Exception:
                continue # Table might not exist yet
                
        conn.close()
        return all_posts

def run_analysis(coin):
    coin = coin.upper()
    db_interface = BridgeDB()
    
    # 1. Sentiment (Fetch from all tables)
    sentiment_model = MemeCoinSentimentModel()
    conn = get_db_connection()
    texts = []
    for table, text_col in [("reddit_posts", "title"), ("tweets", "text"), ("telegram_messages", "message")]:
        try:
            rows = conn.execute(
                f"SELECT {text_col} FROM {table} WHERE coin_mentioned = ? ORDER BY 1 DESC LIMIT 30",
                (coin,)
            ).fetchall()
            texts += [r[0] for r in rows if r[0]]
        except Exception:
            continue
    conn.close()
    if texts:
        raw_results = sentiment_model.predict(texts)
        # Aggregate
        pos = sum(1 for r in raw_results if r['label'] == 'positive')
        neg = sum(1 for r in raw_results if r['label'] == 'negative')
        neu = len(raw_results) - pos - neg
        total = len(raw_results)
        sentiment_results = {
            "positive": round(pos/total * 100),
            "negative": round(neg/total * 100),
            "neutral": round(neu/total * 100),
            "fomo": round(sum(r['scores'].get('fomo', 0) for r in raw_results) / total * 100),
            "score": round(sum(r['confidence'] * 100 for r in raw_results if r['label'] == 'positive') / total)
        }
    else:
        sentiment_results = {"positive": 50, "neutral": 50, "negative": 0, "fomo": 0, "score": 50}
    
    # 2. Hype
    hype_calc = HypeCalculator()
    hype_results = hype_calc.compute_hype_score(coin, db_interface)
    
    # 3. Price Prediction (needs stats)
    # This is a simplified mock of stats the model expects
    stats = {
        'sentiment_pos_1h': 0.6, 'sentiment_pos_4h': 0.5, 'sentiment_pos_24h': 0.4,
        'sentiment_neg_1h': 0.1, 'fomo_ratio_1h': 0.2, 'hype_score': hype_results['hype_score'],
        'velocity': hype_results['velocity'], 'influencer_mentions_24h': 2,
        'mention_change_rate': 15.0, 'reddit_post_delta': 5, 'engagement_sum_4h': 100,
        'sentiment_momentum': 0.05
    }
    predictor = PriceDirectionPredictor()
    prediction = predictor.predict(stats)
    
    # 4. Final Response
    return {
        "coin": coin,
        "sentiment": sentiment_results,
        "hype": hype_results,
        "prediction": prediction,
        "mentions": len(recent_posts)
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "No coin provided"}))
        sys.exit(1)
    
    coin_to_scan = sys.argv[1]
    try:
        results = run_analysis(coin_to_scan)
        print(json.dumps(results))
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)
