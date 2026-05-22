#!/usr/bin/env python3
"""
Script to check prediction accuracy by comparing forecasts with actual data.

This helps you verify if Chronos predictions are close to reality.
"""

import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

def load_forecast_data(job_id):
    """Load forecast data from a completed job."""
    forecast_file = Path(f"results/{job_id}/chronos/chronos_forecasts.json")
    
    if not forecast_file.exists():
        print(f"❌ Forecast file not found: {forecast_file}")
        return None
    
    with open(forecast_file, 'r') as f:
        return json.load(f)

def load_historical_data(job_id):
    """Load historical data."""
    hist_file = Path(f"results/{job_id}/chronos/historical_data.json")
    
    if not hist_file.exists():
        print(f"❌ Historical file not found: {hist_file}")
        return None
    
    with open(hist_file, 'r') as f:
        return json.load(f)

def calculate_accuracy_metrics(actual, predicted):
    """Calculate accuracy metrics."""
    # Remove NaN values
    mask = ~(np.isnan(actual) | np.isnan(predicted))
    if not mask.any():
        return None
    
    actual_clean = actual[mask]
    predicted_clean = predicted[mask]
    
    # Mean Absolute Error (MAE) - lower is better
    mae = np.mean(np.abs(actual_clean - predicted_clean))
    
    # Mean Absolute Percentage Error (MAPE) - lower is better
    mape_mask = actual_clean != 0
    if mape_mask.any():
        mape = np.mean(np.abs((actual_clean[mape_mask] - predicted_clean[mape_mask]) / 
                             actual_clean[mape_mask])) * 100
    else:
        mape = np.nan
    
    # Root Mean Squared Error (RMSE) - lower is better
    rmse = np.sqrt(np.mean((actual_clean - predicted_clean) ** 2))
    
    # R-squared (R²) - higher is better (1.0 = perfect, 0.0 = baseline)
    ss_res = np.sum((actual_clean - predicted_clean) ** 2)
    ss_tot = np.sum((actual_clean - np.mean(actual_clean)) ** 2)
    r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else np.nan
    
    # Accuracy percentage (inverse of MAPE)
    accuracy = max(0, 100 - mape) if not np.isnan(mape) else np.nan
    
    return {
        'MAE': mae,
        'MAPE': mape,
        'RMSE': rmse,
        'R2': r2,
        'Accuracy': accuracy
    }

def check_predictions(job_id):
    """Check prediction accuracy for a job."""
    print("=" * 80)
    print("PREDICTION ACCURACY CHECK")
    print("=" * 80)
    print(f"\nJob ID: {job_id}\n")
    
    # Load data
    forecasts = load_forecast_data(job_id)
    historical = load_historical_data(job_id)
    
    if not forecasts or not historical:
        return
    
    print(f"Found forecasts for {len(forecasts)} series\n")
    
    # Check each series
    for series_name, forecast_data in forecasts.items():
        print("-" * 80)
        print(f"Series: {series_name}")
        print("-" * 80)
        
        if series_name not in historical:
            print(f"⚠️  No historical data found for {series_name}\n")
            continue
        
        hist_data = historical[series_name]
        
        # Check each horizon
        for horizon_key, horizon_data in forecast_data.items():
            if not horizon_data or 'mean' not in horizon_data:
                continue
            
            mean_forecast = np.array(horizon_data['mean'])
            
            if len(mean_forecast) == 0:
                print(f"  {horizon_key}: No forecast data\n")
                continue
            
            print(f"\n  Horizon: {horizon_key}")
            print(f"  Forecast values: {mean_forecast[:3]}... (showing first 3)")
            print(f"  Forecast range: [{mean_forecast.min():.4f}, {mean_forecast.max():.4f}]")
            print(f"  Forecast mean: {mean_forecast.mean():.4f}")
            
            # Get last few historical values for comparison
            hist_values = np.array(hist_data['values'])
            last_hist = hist_values[-min(6, len(hist_values)):]
            
            print(f"  Last historical values: {last_hist}")
            print(f"  Historical range: [{last_hist.min():.4f}, {last_hist.max():.4f}]")
            print(f"  Historical mean: {last_hist.mean():.4f}")
            
            # Check if forecast is in reasonable range
            hist_std = np.std(hist_values)
            hist_mean = np.mean(hist_values)
            
            # Forecast should be within 3 standard deviations of historical mean
            reasonable_min = hist_mean - 3 * hist_std
            reasonable_max = hist_mean + 3 * hist_std
            
            in_range = np.all((mean_forecast >= reasonable_min) & (mean_forecast <= reasonable_max))
            
            if in_range:
                print(f"  ✅ Forecast is in reasonable range")
            else:
                print(f"  ⚠️  Forecast may be outside reasonable range")
                print(f"     Expected range: [{reasonable_min:.4f}, {reasonable_max:.4f}]")
        
        print()

def compare_with_actual_future(job_id, actual_future_data=None):
    """
    Compare predictions with actual future data if available.
    
    Args:
        job_id: Job ID to check
        actual_future_data: Dict with series names as keys and future values as arrays
    """
    if not actual_future_data:
        print("\n" + "=" * 80)
        print("TO CHECK AGAINST ACTUAL FUTURE DATA:")
        print("=" * 80)
        print("""
If you have actual data from the future (after the forecast date), you can check accuracy:

1. Collect the actual values for the forecast period
2. Run this script with actual data:

    actual_data = {
        'ChatGPT': [0.65, 0.67, 0.69, 0.71, 0.73, 0.75],  # 6 months of actual data
        'cs.AI': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        # ... more series
    }
    
    compare_with_actual_future(job_id, actual_data)

3. The script will calculate MAE, MAPE, RMSE, R², and Accuracy percentage
        """)
        return
    
    forecasts = load_forecast_data(job_id)
    if not forecasts:
        return
    
    print("\n" + "=" * 80)
    print("ACCURACY AGAINST ACTUAL FUTURE DATA")
    print("=" * 80)
    
    for series_name, actual_values in actual_future_data.items():
        if series_name not in forecasts:
            continue
        
        print(f"\n{series_name}:")
        print("-" * 40)
        
        for horizon_key, horizon_data in forecasts[series_name].items():
            if 'mean' not in horizon_data:
                continue
            
            predicted = np.array(horizon_data['mean'])
            actual = np.array(actual_values[:len(predicted)])
            
            if len(actual) == 0 or len(predicted) == 0:
                continue
            
            metrics = calculate_accuracy_metrics(actual, predicted)
            
            if metrics:
                print(f"\n  {horizon_key}:")
                print(f"    MAE:      {metrics['MAE']:.4f} (lower is better)")
                print(f"    MAPE:     {metrics['MAPE']:.2f}% (lower is better)")
                print(f"    RMSE:     {metrics['RMSE']:.4f} (lower is better)")
                print(f"    R²:       {metrics['R2']:.4f} (higher is better, max 1.0)")
                print(f"    Accuracy: {metrics['Accuracy']:.2f}% (higher is better)")
                
                # Interpretation
                if metrics['Accuracy'] >= 90:
                    print(f"    ✅ Excellent prediction!")
                elif metrics['Accuracy'] >= 80:
                    print(f"    ✅ Good prediction")
                elif metrics['Accuracy'] >= 70:
                    print(f"    ⚠️  Fair prediction")
                else:
                    print(f"    ❌ Poor prediction - needs improvement")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python check_prediction_accuracy.py <job_id>")
        print("\nExample:")
        print("  python check_prediction_accuracy.py b9b46611-4f8e-4e2b-9a2f-5b9852e9c43a")
        print("\nTo find job IDs, check the 'results' directory:")
        print("  dir results")
        sys.exit(1)
    
    job_id = sys.argv[1]
    check_predictions(job_id)
    compare_with_actual_future(job_id)
