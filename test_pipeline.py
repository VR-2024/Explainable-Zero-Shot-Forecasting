#!/usr/bin/env python3
"""
Test script to run individual pipeline stages for debugging.
"""

import sys
import logging
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.config import Config
from src.data.ingestion import DataIngestionPipeline
from src.data.preprocessing import TimeSeriesPreprocessor

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_data_ingestion():
    """Test data ingestion stage."""
    print("Testing Data Ingestion...")
    
    config = Config()
    ingester = DataIngestionPipeline(config)
    
    try:
        # Test Google Trends ingestion
        print("Fetching Google Trends data...")
        trends_data, arxiv_data = ingester.ingest_all_data()
        
        print(f"Trends data shape: {trends_data.shape}")
        print(f"Trends columns: {list(trends_data.columns)}")
        print(f"Trends date range: {trends_data.index.min()} to {trends_data.index.max()}")
        
        print(f"arXiv data shape: {arxiv_data.shape}")
        print(f"arXiv columns: {list(arxiv_data.columns)}")
        print(f"arXiv date range: {arxiv_data.index.min()} to {arxiv_data.index.max()}")
        
        return trends_data, arxiv_data
        
    except Exception as e:
        print(f"Data ingestion failed: {e}")
        return None, None

def test_preprocessing(trends_data, arxiv_data):
    """Test preprocessing stage."""
    if trends_data is None or arxiv_data is None:
        print("Skipping preprocessing - no data available")
        return None, None, None
    
    print("\nTesting Preprocessing...")
    
    config = Config()
    preprocessor = TimeSeriesPreprocessor(config)
    
    try:
        processed_trends, processed_arxiv, metadata = preprocessor.preprocess_pipeline(
            trends_data, arxiv_data
        )
        
        print(f"Processed trends shape: {processed_trends.shape}")
        print(f"Processed arXiv shape: {processed_arxiv.shape}")
        print(f"Preprocessing metadata: {metadata}")
        
        return processed_trends, processed_arxiv, metadata
        
    except Exception as e:
        print(f"Preprocessing failed: {e}")
        return None, None, None

if __name__ == "__main__":
    print("=" * 60)
    print("PIPELINE COMPONENT TESTING")
    print("=" * 60)
    
    # Test data ingestion
    trends_data, arxiv_data = test_data_ingestion()
    
    # Test preprocessing
    if trends_data is not None and arxiv_data is not None:
        processed_trends, processed_arxiv, metadata = test_preprocessing(trends_data, arxiv_data)
        
        if processed_trends is not None:
            print("\n✓ Data ingestion and preprocessing completed successfully!")
            print(f"Final processed data shape: {processed_trends.shape[0] + processed_arxiv.shape[0]} samples")
        else:
            print("\n✗ Preprocessing failed")
    else:
        print("\n✗ Data ingestion failed")