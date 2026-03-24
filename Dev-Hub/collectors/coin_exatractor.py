# coin_extractor.py
import re

COIN_PATTERNS = {
    'DOGE': r'\b(doge|dogecoin|\$doge)\b',
    'PEPE': r'\b(pepe|pepecoin|\$pepe)\b',
    'WIF':  r'\b(wif|dogwifhat|\$wif)\b',
    'BONK': r'\b(bonk|\$bonk)\b',
    'SHIB': r'\b(shib|shibainu|\$shib)\b',
    'FLOKI': r'\b(floki|\$floki)\b',
}

def extract_coins(text):
    text_lower = text.lower()
    found = []
    for coin, pattern in COIN_PATTERNS.items():
        if re.search(pattern, text_lower):
            found.append(coin)
    return found
