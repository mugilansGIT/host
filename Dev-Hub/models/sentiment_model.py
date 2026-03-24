# models/sentiment_model.py
import torch
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification

class MemeCoinSentimentModel:
    # Uses a properly fine-tuned financial/crypto sentiment model
    MODEL_NAME = 'ProsusAI/finbert'
    LABELS = ['positive', 'negative', 'neutral']

    def __init__(self, checkpoint=None):
        model_path = checkpoint or self.MODEL_NAME
        print(f"Loading tokenizer from {model_path}...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)

        print("Loading model...")
        self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model.to(self.device)
        self.model.eval()
        print(f"✅ Model loaded on {self.device}")

    def predict(self, texts: list) -> list:
        if not texts:
            return []
        inputs = self.tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=128,
            return_tensors='pt'
        ).to(self.device)

        with torch.no_grad():
            logits = self.model(**inputs).logits

        probs = torch.softmax(logits, dim=-1).cpu().numpy()

        # Map to our label format
        id2label = self.model.config.id2label
        results = []
        for p in probs:
            label_idx = int(np.argmax(p))
            label = id2label[label_idx].lower()
            scores = {id2label[i].lower(): float(p[i]) for i in range(len(p))}
            # Add fomo as derived signal
            fomo_score = scores.get('positive', 0) * 0.4
            scores['fomo'] = round(fomo_score, 4)
            results.append({
                'label': label,
                'scores': scores,
                'confidence': float(np.max(p))
            })
        return results

    def predict_single(self, text: str) -> dict:
        return self.predict([text])[0]

    def get_sentiment_score(self, text: str) -> float:
        """Returns a score from -1 (negative) to +1 (positive)"""
        result = self.predict_single(text)
        pos = result['scores'].get('positive', 0)
        neg = result['scores'].get('negative', 0)
        return round(pos - neg, 4)


# ── Quick test ──────────────────────────────────────────
if __name__ == "__main__":
    model = MemeCoinSentimentModel()

    test_posts = [
        "DOGE is going to the moon!! 🚀🚀 Buy now before it's too late!",
        "This looks like a rug pull, team is suspicious and volume is fake",
        "PEPE trading volume is up 40% today",
        "Everyone is loading up on WIF, don't get left behind! LFG!!",
        "Massive dump incoming, whales are selling everything",
        "Just bought more BONK, this community is incredible 🔥",
    ]

    print("\n── Sentiment Results ─────────────────────────")
    for post in test_posts:
        result = model.predict_single(post)
        score  = model.get_sentiment_score(post)
        bar    = "🟢" if result['label'] == 'positive' else "🔴" if result['label'] == 'negative' else "🟡"
        print(f"\n{bar} Text      : {post[:65]}")
        print(f"   Label     : {result['label'].upper()}")
        print(f"   Confidence: {result['confidence']:.2%}")
        print(f"   Score     : {score:+.4f}  (-1=bearish  +1=bullish)")