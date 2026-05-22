#!/usr/bin/env python3
"""
Real-World Prediction Test
Train on data up to Dec 2025, predict Jan-Feb 2026, compare with actual
"""

import sys
import os
sys.path.insert(0, os.path.abspath('.'))

import pandas as pd
import numpy as np
from datetime import datetime
from src.data.ingestion import GoogleTrendsIngester
from src.models.chronos_model import ChronosForecaster
from src.config import Config
import torch

print("=" * 80)
print("REAL-WORLD PREDICTION TEST")
print("=" * 80)
print("Task: Predict Jan-Feb 2026 using data up to Dec 2025")
print("Then compare predictions with actual Jan-Feb 2026 data")
print("=" * 80)

# Step 1: Get real data
print("\n[Step 1] Fetching Real Data...")
print("-" * 80)
ingestion = GoogleTrendsIngester()

# Get Google Trends data for ChatGPT
print("Fetching Google Trends data for 'ChatGPT'...")
trends_data = ingestion.get_trends_data(
    keywords=["ChatGPT"],
    timeframe="2023-01-01 2026-02-28",
    use_cache=True
)

if trends_data is None or trends_data.empty:
    print("❌ Failed to fetch data. Using cached data instead...")
    # Try to load any cached trends data
    cache_files = list(ingestion.cache_dir.glob("trends_*.csv"))
    if cache_files:
        trends_data = pd.read_csv(cache_files[0], index_col=0, parse_dates=True)
        if 'ChatGPT' in trends_data.columns:
            trends_data = trends_data[['ChatGPT']]
        else:
            print("❌ No ChatGPT data in cache. Exiting.")
            sys.exit(1)
    else:
        print("❌ No cached data available. Exiting.")
        sys.exit(1)

print(f"✓ Data fetched: {len(trends_data)} data points")
print(f"  Date range: {trends_data.index[0]} to {trends_data.index[-1]}")

# Step 2: Split data
print("\n[Step 2] Splitting Data...")
print("-" * 80)

# Training: Everything up to Dec 2025
train_end = "2025-12-01"
# Test: Jan-Feb 2026
test_start = "2026-01-01"
test_end = "2026-02-01"

train_data = trends_data[trends_data.index <= train_end]
test_data = trends_data[(trends_data.index >= test_start) & (trends_data.index <= test_end)]

print(f"Training data: {len(train_data)} points (up to {train_end})")
print(f"Test data: {len(test_data)} points ({test_start} to {test_end})")

if len(test_data) == 0:
    print("❌ No test data available for Jan-Feb 2026")
    print("   This means we don't have actual data to compare against yet")
    print("   The model can still make predictions, but we can't validate them")
    test_data = None

# Show last 5 training points
print("\nLast 5 training data points:")
for date, val in train_data.tail(5).iterrows():
    print(f"  {date.strftime('%Y-%m-%d')}: {val.values[0]:.4f}")

if test_data is not None and len(test_data) > 0:
    print("\nActual test data (Jan-Feb 2026):")
    for date, val in test_data.iterrows():
        print(f"  {date.strftime('%Y-%m-%d')}: {val.values[0]:.4f}")

# Step 3: Prepare data for Chronos
print("\n[Step 3] Preparing Data for Chronos...")
print("-" * 80)

# Normalize training data
train_values = train_data['ChatGPT'].values
train_min = train_values.min()
train_max = train_values.max()
train_normalized = (train_values - train_min) / (train_max - train_min + 1e-8)

print(f"Training data range: {train_min:.2f} to {train_max:.2f}")
print(f"Normalized range: {train_normalized.min():.4f} to {train_normalized.max():.4f}")

# Step 4: Load Chronos model
print("\n[Step 4] Loading Chronos Model...")
print("-" * 80)
config = Config()
model = ChronosForecaster(config)
model.load_model()
print("✓ Chronos model loaded")

# Step 5: Make predictions
print("\n[Step 5] Making Predictions...")
print("-" * 80)

# Use last 12 months as context (or all data if less than 12)
context_length = min(12, len(train_normalized))
context = train_normalized[-context_length:]

print(f"Using last {context_length} months as context")
print(f"Predicting next 2 months (Jan-Feb 2026)")

# Predict 2 months ahead
prediction_length = 2

# Create a pandas Series for the model
context_series = pd.Series(context, name='ChatGPT')

forecast_result = model.forecast_series(
    series=context_series,
    horizon=prediction_length
)

# Extract forecast components
forecast = {
    'mean': forecast_result['mean'],
    'p10': forecast_result['p10'],
    'p50': forecast_result['p50'],
    'p90': forecast_result['p90']
}

# Denormalize predictions
pred_mean = forecast['mean'] * (train_max - train_min) + train_min
pred_p10 = forecast['p10'] * (train_max - train_min) + train_min
pred_p50 = forecast['p50'] * (train_max - train_min) + train_min
pred_p90 = forecast['p90'] * (train_max - train_min) + train_min

print("\n✓ Predictions generated")

# Step 6: Display predictions
print("\n[Step 6] Prediction Results")
print("=" * 80)

months = ["Jan 2026", "Feb 2026"]
for i, month in enumerate(months):
    print(f"\n{month}:")
    print(f"  Predicted (Mean):  {pred_mean[i]:.2f}")
    print(f"  Confidence Range:  {pred_p10[i]:.2f} (P10) to {pred_p90[i]:.2f} (P90)")
    print(f"  Median (P50):      {pred_p50[i]:.2f}")

# Step 7: Compare with actual if available
if test_data is not None and len(test_data) > 0:
    print("\n[Step 7] Comparing with Actual Data")
    print("=" * 80)
    
    actual_values = test_data['ChatGPT'].values[:prediction_length]
    
    # Calculate errors
    errors = []
    for i, month in enumerate(months[:len(actual_values)]):
        actual = actual_values[i]
        predicted = pred_mean[i]
        error = abs(actual - predicted)
        pct_error = (error / (actual + 1e-8)) * 100
        
        print(f"\n{month}:")
        print(f"  Actual:     {actual:.2f}")
        print(f"  Predicted:  {predicted:.2f}")
        print(f"  Error:      {error:.2f}")
        print(f"  Error %:    {pct_error:.1f}%")
        
        # Check if actual falls within confidence interval
        in_range = pred_p10[i] <= actual <= pred_p90[i]
        print(f"  Within P10-P90 range: {'✓ YES' if in_range else '✗ NO'}")
        
        errors.append(error)
    
    # Overall metrics
    mae = np.mean(errors)
    rmse = np.sqrt(np.mean([e**2 for e in errors]))
    mape = np.mean([abs(actual_values[i] - pred_mean[i]) / (actual_values[i] + 1e-8) * 100 
                    for i in range(len(actual_values))])
    
    print("\n" + "=" * 80)
    print("OVERALL PERFORMANCE METRICS")
    print("=" * 80)
    print(f"MAE (Mean Absolute Error):  {mae:.2f}")
    print(f"RMSE (Root Mean Squared):   {rmse:.2f}")
    print(f"MAPE (Mean Absolute % Err): {mape:.1f}%")
    
    if mape < 10:
        print("\n✓ EXCELLENT: Model predictions are highly accurate (<10% error)")
    elif mape < 20:
        print("\n✓ GOOD: Model predictions are reasonably accurate (<20% error)")
    elif mape < 30:
        print("\n⚠ FAIR: Model predictions have moderate error (<30% error)")
    else:
        print("\n✗ POOR: Model predictions have high error (>30% error)")
else:
    print("\n[Step 7] Actual Data Not Available")
    print("=" * 80)
    print("Cannot validate predictions - actual Jan-Feb 2026 data not yet available")
    print("The predictions above are the model's best estimate based on historical data")

print("\n" + "=" * 80)
print("TEST COMPLETE")
print("=" * 80)
