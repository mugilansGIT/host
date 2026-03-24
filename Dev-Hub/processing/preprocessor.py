# preprocessor.py
import re
import emoji
from nltk.tokenize import TweetTokenizer

CRYPTO_SLANG = {
    'wen': 'when', 'gm': 'good morning', 'wagmi': 'we are all gonna make it',
    'ngmi': 'not gonna make it', 'hodl': 'hold', 'fud': 'fear uncertainty doubt',
    'lfg': 'lets go', 'nfa': 'not financial advice', 'dyor': 'do your own research',
    'rekt': 'wrecked', 'moon': 'price increase significantly', 'dump': 'price fall',
    'ape': 'buy impulsively', 'shill': 'promote aggressively', 'rug': 'scam exit',
    'based': 'legitimate', 'chad': 'confident holder', 'fomo': 'fear of missing out'
}

def preprocess(text: str) -> str:
    # 1. URLs
    text = re.sub(r'http\S+|www\.\S+', ' URL ', text)
    # 2. Cashtags
    text = re.sub(r'\$[A-Z]{2,10}', ' COIN_TOKEN ', text)
    # 3. Emojis
    text = emoji.demojize(text, delimiters=(' ', ' '))
    # 4. Username
    text = re.sub(r'@\w+', ' USER_TOKEN ', text)
    # 5. Repeated chars
    text = re.sub(r'(.)\1{2,}', r'\1\1', text)
    # 6. Slang
    for slang, expansion in CRYPTO_SLANG.items():
        text = re.sub(r'\b' + slang + r'\b', expansion, text, flags=re.IGNORECASE)
    # 7. Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text.lower()
