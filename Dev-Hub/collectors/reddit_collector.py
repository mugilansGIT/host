# twitter_collector.py
import tweepy
import json
from kafka import KafkaProducer

class TwitterCollector:
    def __init__(self, bearer_token, coins):
        self.client = tweepy.StreamingClient(bearer_token)
        self.producer = KafkaProducer(
            bootstrap_servers='localhost:9092',
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        self.coins = coins  # e.g., ['DOGE', 'PEPE', 'WIF']
    
    def add_rules(self):
        rules = [
            tweepy.StreamRule(f"({coin} OR #{coin}) lang:en -is:retweet")
            for coin in self.coins
        ]
        self.client.add_rules(rules)
    
    def on_tweet(self, tweet):
        data = {
            'id': tweet.id,
            'text': tweet.text,
            'coin': self._extract_coin(tweet.text),
            'timestamp': tweet.created_at.isoformat(),
            'platform': 'twitter',
            'likes': tweet.public_metrics.get('like_count', 0),
            'retweets': tweet.public_metrics.get('retweet_count', 0),
        }
        self.producer.send('raw_social_feed', data)
