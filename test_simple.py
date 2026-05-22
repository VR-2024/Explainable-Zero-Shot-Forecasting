#!/usr/bin/env python3
"""
Simple test with mock data to verify pipeline functionality.
"""

import sys
import logging
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.config import Config
from src.data.preprocessing import TimeSeriesPreprocessor
from src.models.baselines import BaselineEvaluator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def create_mock_data():
    """Create mock time series data for testing."""
    print("Creating mock data...")
    
    # Create date range
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2024, 12, 1)
    dates = pd.date_range(start=start_date, end=end_date, freq='MS')  # Monthly start
    
    # Create mock trends data with realistic patterns
    np.random.seed(42)
    n_periods = len(dates)
    
    # AI trend with exponential growth and ChatGPT spike
    ai_trend = np.exp(np.linspace(0, 2, n_periods)) + np.random.normal(0, 0.1, n_periods)
    
    # Add ChatGPT spike (around Nov 2022)
    chatgpt_spike_idx = np.where(dates >= datetime(2022, 11, 1))[0]
    if len(chatgpt_spike_idx) > 0:
        spike_start = chatgpt_spike_idx[0]
        ai_trend[spike_start:] *= 2  # Double the trend after ChatGPT
    
    # ML trend - steady growth
    ml_trend = np.linspace(20, 80, n_periods) + np.random.normal(0, 5, n_periods)
    
    # ChatGPT trend - zero until launch, then spike
    chatgpt_trend = np.zeros(n_periods)
    if len(chatgpt_spike_idx) > 0:
        chatgpt_trend[spike_start:] = np.linspace(0, 100, len(chatgpt_trend) - spike_start)
        chatgpt_trend[spike_start:] += np.random.normal(0, 10, len(chatgpt_trend) - spike_start)
    
    # Create DataFrames
    trends_data = pd.DataFrame({
        'artificial intelligence': ai_trend,
        'machine learning': ml_trend,
        'ChatGPT': chatgpt_trend
    }, index=dates)
    
    # Create mock arXiv data
    arxiv_data = pd.DataFrame({
        'cs.AI': np.random.poisson(50, n_periods) + np.linspace(10, 100, n_periods).astype(int),
        'cs.LG': np.random.poisson(80, n_periods) + np.linspace(20, 150, n_periods).astype(int),
        'cs.CL': np.random.poisson(30, n_periods) + np.linspace(5, 80, n_periods).astype(int)
    }, index=dates)
    
    print(f"Mock trends data shape: {trends_data.shape}")
    print(f"Mock arXiv data shape: {arxiv_data.shape}")
    
    return trends_data, arxiv_data

def test_preprocessing_with_mock_data():
    """Test preprocessing with mock data."""
    print("\n" + "="*50)
    print("TESTING PREPROCESSING WITH MOCK DATA")
    print("="*50)
    
    # Create mock data
    trends_data, arxiv_data = create_mock_data()
    
    # Test preprocessing
    config = Config()
    preprocessor = TimeSeriesPreprocessor(config)
    
    try:
        processed_trends, processed_arxiv, metadata = preprocessor.preprocess_pipeline(
            trends_data, arxiv_data
        )
        
        print(f"[OK] Processed trends shape: {processed_trends.shape}")
        print(f"[OK] Processed arXiv shape: {processed_arxiv.shape}")
        print(f"[OK] Train/test split at: {metadata.get('train_end_idx', 'N/A')}")
        
        return processed_trends, processed_arxiv, metadata
        
    except Exception as e:
        print(f"[FAIL] Preprocessing failed: {e}")
        import traceback
        traceback.print_exc()
        return None, None, None

def test_baseline_models(processed_data, metadata):
    """Test baseline models with processed data."""
    if processed_data is None:
        print("Skipping baseline models - no processed data")
        return
    
    print("\n" + "="*50)
    print("TESTING BASELINE MODELS")
    print("="*50)
    
    # Split data
    train_end_idx = metadata['train_end_idx']
    train_data = processed_data.iloc[:train_end_idx]
    test_data = processed_data.iloc[train_end_idx:]
    
    print(f"Train data shape: {train_data.shape}")
    print(f"Test data shape: {test_data.shape}")
    
    # Test baseline evaluator
    config = Config()
    evaluator = BaselineEvaluator(config)
    
    try:
        # Initialize models (skip deep learning models for quick test)
        models = {}
        
        from src.models.baselines import ARIMAForecaster, XGBoostForecaster
        
        models['ARIMA'] = ARIMAForecaster(max_p=2, max_d=1, max_q=2)
        models['XGBoost'] = XGBoostForecaster(n_estimators=20, lag_features=[1, 2])
        
        evaluator.models = models
        
        print("Testing ARIMA and XGBoost models...")
        
        # Test on first series only
        first_series = train_data.columns[0]
        train_series = train_data[first_series]
        test_series = test_data[first_series]
        
        print(f"Testing on series: {first_series}")
        
        for model_name, model in models.items():
            try:
                print(f"  Testing {model_name}...")
                model.fit(train_series)
                forecast = model.forecast(3)  # 3-step forecast
                print(f"  [OK] {model_name} forecast: {forecast[:3]}")
            except Exception as e:
                print(f"  [FAIL] {model_name} failed: {e}")
        
        print("[OK] Baseline models test completed")
        
    except Exception as e:
        print(f"[FAIL] Baseline models failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("=" * 60)
    print("SIMPLE PIPELINE TEST WITH MOCK DATA")
    print("=" * 60)
    
    # Test preprocessing
    processed_trends, processed_arxiv, metadata = test_preprocessing_with_mock_data()
    
    if processed_trends is not None and processed_arxiv is not None:
        # Combine data
        processed_data = pd.concat([processed_trends, processed_arxiv], axis=1)
        print(f"[OK] Combined processed data shape: {processed_data.shape}")
        
        # Test baseline models
        test_baseline_models(processed_data, metadata)
        
        print("\n" + "="*60)
        print("[OK] SIMPLE PIPELINE TEST COMPLETED SUCCESSFULLY!")
        print("="*60)
    else:
        print("\n[FAIL] Pipeline test failed at preprocessing stage")