# anomaly_detector.py
from scipy import stats
import numpy as np

def detect_spike(hourly_counts: list[int], threshold_sigma=3.0) -> bool:
    """Z-score spike detection on hourly mention counts."""
    if len(hourly_counts) < 24:
        return False
    
    baseline = hourly_counts[:-1]  # All but current hour
    current = hourly_counts[-1]
    
    z_score = (current - np.mean(baseline)) / max(np.std(baseline), 1)
    
    return z_score > threshold_sigma, float(z_score)
