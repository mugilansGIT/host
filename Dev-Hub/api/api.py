# api.py
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import asyncio

app = FastAPI(title="MEMESCAN Sentiment API", version="1.0.0")

class AnalyzeRequest(BaseModel):
    text: str
    coin: Optional[str] = None
    platform: Optional[str] = 'unknown'

class AnalyzeResponse(BaseModel):
    label: str
    scores: dict
    confidence: float
    coin: Optional[str]
    processed_text: str

@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_post(req: AnalyzeRequest):
    cleaned = preprocessor.preprocess(req.text)
    coins = req.coin or extract_coins(req.text)
    result = model.predict([cleaned])[0]
    return AnalyzeResponse(
        label=result['label'],
        scores=result['scores'],
        confidence=result['confidence'],
        coin=coins[0] if coins else None,
        processed_text=cleaned
    )

@app.get("/coin/{symbol}/metrics")
async def get_coin_metrics(symbol: str):
    symbol = symbol.upper()
    metrics = await db.get_live_metrics(symbol)
    if not metrics:
        raise HTTPException(status_code=404, detail=f"No data for {symbol}")
    hype = hype_calculator.compute_hype_score(symbol, db)
    return { **metrics, **hype }

@app.get("/coin/{symbol}/predict")
async def get_prediction(symbol: str, timeframe: str = "24h"):
    stats = await db.get_coin_stats(symbol)
    prediction = price_predictor.predict(stats)
    return { 'coin': symbol, 'timeframe': timeframe, **prediction }
