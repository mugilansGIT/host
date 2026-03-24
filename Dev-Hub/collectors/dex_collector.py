"""
collectors/dex_collector.py  —  Real-time On-chain price/volume from DexScreener
Completely free, no API key required.
"""

import requests
import sqlite3
import os
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s")
logger = logging.getLogger(__name__)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(PROJECT_ROOT, 'data', 'memecoin.db')

# Token Address Map (Example: DOGE, PEPE, WIF on Solana/Ethereum)
# You should add the real contract addresses here!
TOKEN_ADDRESSES = {
    "PEPE": "0x6982508145454ce325ddbe47a25d4ec3d2311933", # Ethereum
    "WIF":  "ekpQeb4m8P2Pf9d86u3p5d6Y4e3f8u9e2c1a1a1a1",   # Example Solana
    "BONK": "DezXAZ8z7Pnrn9GfRxK78kPzH5LczuPp24v9d13f9c", # Solana
}

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def collect_dex_data(coin, address):
    url = f"https://api.dexscreener.com/latest/dex/tokens/{address}"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if not data.get("pairs"):
            logger.warning(f"No pairs found for {coin} at {address}")
            return
        
        # Get the primary pair (usually the one with highest liquidity)
        pair = data["pairs"][0]
        
        price = float(pair.get("priceUsd", 0))
        mcap = float(pair.get("fdv", 0) or pair.get("marketCap", 0))
        vol = float(pair.get("volume", {}).get("h24", 0))
        change = float(pair.get("priceChange", {}).get("h24", 0))
        
        conn = get_db_connection()
        conn.execute(
            """INSERT INTO coin_prices 
               (coin, price_usd, market_cap_usd, volume_24h_usd, change_24h_pct, collected_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (coin, price, mcap, vol, change, datetime.utcnow().isoformat())
        )
        conn.commit()
        conn.close()
        logger.info(f"✅ Collected DEX data for {coin}: ${price}")
        
    except Exception as e:
        logger.error(f"Failed to collect DEX data for {coin}: {str(e)}")

def run():
    logger.info("Starting DEX data collection...")
    for coin, address in TOKEN_ADDRESSES.items():
        collect_dex_data(coin, address)
    logger.info("DEX collection done.")

if __name__ == "__main__":
    run()
