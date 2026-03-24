# model.py
from transformers import (
    AutoTokenizer, AutoModelForSequenceClassification,
    TrainingArguments, Trainer
)
import torch
import numpy as np

class MemeCoinSentimentModel:
    LABELS = ['negative', 'neutral', 'positive', 'fomo']
    MODEL_NAME = 'vinai/bertweet-base'
    
    def __init__(self, checkpoint=None):
        self.tokenizer = AutoTokenizer.from_pretrained(self.MODEL_NAME)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            checkpoint or self.MODEL_NAME,
            num_labels=4,
            id2label={i: l for i, l in enumerate(self.LABELS)},
            label2id={l: i for i, l in enumerate(self.LABELS)}
        )
    
    def predict(self, texts: list[str]) -> list[dict]:
        inputs = self.tokenizer(
            texts, padding=True, truncation=True,
            max_length=128, return_tensors='pt'
        )
        with torch.no_grad():
            logits = self.model(**inputs).logits
        probs = torch.softmax(logits, dim=-1).numpy()
        return [
            {
                'label': self.LABELS[np.argmax(p)],
                'scores': {l: float(p[i]) for i, l in enumerate(self.LABELS)},
                'confidence': float(np.max(p))
            }
            for p in probs
        ]
