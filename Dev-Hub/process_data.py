import pandas as pd
import torch
import os
import sys
from tqdm import tqdm
from models.sentiment_model import MemeCoinSentimentModel
from processing.preprocessor import preprocess

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = "data/synthetic_400mb.csv"
OUTPUT_PATH = "data/aggregated_stats.csv"
CHUNK_SIZE = 5000  # Default chunk size for full processing

def process_chunks():
    print(f"Current Working Directory: {os.getcwd()}")
    abs_data_path = os.path.abspath(DATA_PATH)
    print(f"Absolute DATA_PATH: {abs_data_path}")
    print(f"File exists: {os.path.exists(abs_data_path)}")
    
    if not os.path.exists(abs_data_path):
        print(f"Error: {DATA_PATH} not found.")
        return

    print(f"Loading sentiment model...")
    model = MemeCoinSentimentModel()
    
    all_aggregated_data = []
    
    print(f"Processing {DATA_PATH} in chunks of {CHUNK_SIZE}...")
    
    # Use chunksize to read the large file, skipping the malformed row 1
    chunks = pd.read_csv(DATA_PATH, chunksize=CHUNK_SIZE, skiprows=[1])
    
    for i, chunk in enumerate(tqdm(chunks)):
        # Normalize columns
        chunk.columns = [str(c).strip().lower() for c in chunk.columns]
        
        # Find columns robustly
        text_col = next((c for c in chunk.columns if 'text' in c), None)
        coin_col = next((c for c in chunk.columns if 'coin' in c or 'symbol' in c), 'coin_mentioned')
        ts_col = next((c for c in chunk.columns if 'utc' in c or 'timestamp' in c), None)

        # 1. Preprocess text
        if text_col and text_col in chunk.columns:
            chunk['processed_text'] = chunk[text_col].fillna('').astype(str).apply(preprocess)
            
            # 2. Get Sentiment (in batch for speed)
            all_texts = chunk['processed_text'].tolist()
            sentiment_results = model.predict(all_texts)
            
            # 3. Add sentiment scores back to chunk
            chunk['sentiment_pos'] = [r['scores'].get('positive', 0) for r in sentiment_results]
            chunk['sentiment_neg'] = [r['scores'].get('negative', 0) for r in sentiment_results]
            chunk['fomo_score'] = [r['scores'].get('fomo', 0) for r in sentiment_results]
            chunk['sentiment_label'] = [r['label'] for r in sentiment_results]
        else:
            chunk['sentiment_pos'] = 0.0
            chunk['sentiment_neg'] = 0.0
            chunk['fomo_score'] = 0.0
            chunk['sentiment_label'] = 'neutral'

        # 4. Convert timestamp to datetime for grouping
        if ts_col:
            chunk['dt'] = pd.to_datetime(chunk[ts_col], unit='s', errors='coerce')
            chunk['hour'] = chunk['dt'].dt.floor('h')
        
        # 5. Aggregate stats per coin_col per hour
        group_cols = [coin_col]
        if 'hour' in chunk.columns:
            group_cols.append('hour')
            
        agg_chunk = chunk.groupby(group_cols).agg({
            'sentiment_pos': 'mean',
            'sentiment_neg': 'mean',
            'fomo_score': 'mean',
            'score': 'sum',           # Reddit score
            'num_comments': 'sum',    # Reddit comments
            'id': 'count'             # Mention count
        }).reset_index()
        
        agg_chunk.rename(columns={'id': 'mention_count'}, inplace=True)
        all_aggregated_data.append(agg_chunk)
        
        # Intermediate save
        if i % 10 == 0:
             temp_agg = pd.concat(all_aggregated_data).groupby(group_cols).agg({
                'sentiment_pos': 'mean',
                'sentiment_neg': 'mean',
                'fomo_score': 'mean',
                'score': 'sum',
                'num_comments': 'sum',
                'mention_count': 'sum'
            }).reset_index()
             temp_agg.to_csv(OUTPUT_PATH, index=False)

    # Final aggregation
    if not all_aggregated_data:
        print("❌ No data was aggregated.")
        return
        
    final_agg = pd.concat(all_aggregated_data).groupby(group_cols).agg({
        'sentiment_pos': 'mean',
        'sentiment_neg': 'mean',
        'fomo_score': 'mean',
        'score': 'sum',
        'num_comments': 'sum',
        'mention_count': 'sum'
    }).reset_index()
    
    final_agg.to_csv(OUTPUT_PATH, index=False)
    print(f"✅ Processing complete. Aggregated stats saved to {OUTPUT_PATH}")

if __name__ == "__main__":
    process_chunks()
