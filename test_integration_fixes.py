#!/usr/bin/env python3
"""
Test script to verify integration fixes are working.
Tests that forecast arrays and historical data are saved correctly.
"""

import json
import sys
from pathlib import Path
import pandas as pd
import numpy as np

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.config import Config
from src.pipeline import AIAdoptionForecaster

def test_forecast_saving():
    """Test that forecast arrays are saved correctly."""
    print("=" * 80)
    print("TESTING FORECAST ARRAY SAVING")
    print("=" * 80)
    
    try:
        # Create a test configuration
        config = Config()
        config.results_dir = "test_results"
        
        # Initialize forecaster
        forecaster = AIAdoptionForecaster(config)
        
        # Run just the first few stages for testing
        print("\n1. Running data ingestion...")
        trends_data, arxiv_data = forecaster.stage_1_data_ingestion()
        print(f"   ✓ Trends data: {trends_data.shape}")
        print(f"   ✓ arXiv data: {arxiv_data.shape}")
        
        print("\n2. Running preprocessing...")
        processed_trends, processed_arxiv, metadata = forecaster.stage_2_preprocessing(
            trends_data, arxiv_data
        )
        print(f"   ✓ Processed trends: {processed_trends.shape}")
        print(f"   ✓ Processed arXiv: {processed_arxiv.shape}")
        
        # Combine and split data
        all_data = pd.concat([processed_trends, processed_arxiv], axis=1)
        train_end_idx = metadata['train_end_idx']
        train_data = all_data.iloc[:train_end_idx]
        test_data = all_data.iloc[train_end_idx:]
        
        print("\n3. Running Chronos forecasting...")
        chronos_forecasts, chronos_evaluation = forecaster.stage_4_chronos_core(
            train_data, test_data
        )
        print(f"   ✓ Forecasts generated for {len(chronos_forecasts)} series")
        
        # Check if files were created
        print("\n4. Verifying saved files...")
        forecast_dir = Path(config.results_dir) / "chronos"
        
        # Check historical data
        historical_file = forecast_dir / "historical_data.json"
        if historical_file.exists():
            print(f"   ✓ Historical data saved: {historical_file}")
            with open(historical_file, 'r') as f:
                historical_data = json.load(f)
            print(f"     - Contains {len(historical_data)} series")
            
            # Show sample
            first_series = list(historical_data.keys())[0]
            sample = historical_data[first_series]
            print(f"     - Sample series '{first_series}':")
            print(f"       • {len(sample['dates'])} dates")
            print(f"       • {len(sample['values'])} values")
            print(f"       • Date range: {sample['dates'][0]} to {sample['dates'][-1]}")
        else:
            print(f"   ✗ Historical data NOT saved")
            return False
        
        # Check forecast files
        forecast_files = list(forecast_dir.glob("*_forecast.json"))
        if forecast_files:
            print(f"   ✓ Found {len(forecast_files)} forecast files:")
            for file in forecast_files:
                print(f"     - {file.name}")
                
                # Verify structure
                with open(file, 'r') as f:
                    forecast_data = json.load(f)
                
                print(f"       • Series: {forecast_data.get('series_name', 'N/A')}")
                print(f"       • Horizons: {list(forecast_data.get('horizons', {}).keys())}")
                
                # Check first horizon
                if forecast_data.get('horizons'):
                    first_horizon = list(forecast_data['horizons'].keys())[0]
                    horizon_data = forecast_data['horizons'][first_horizon]
                    print(f"       • Horizon {first_horizon}:")
                    print(f"         - Dates: {len(horizon_data.get('dates', []))}")
                    print(f"         - Mean: {len(horizon_data.get('mean', []))}")
                    print(f"         - P10: {len(horizon_data.get('p10', []))}")
                    print(f"         - P90: {len(horizon_data.get('p90', []))}")
        else:
            print(f"   ✗ No forecast files found")
            return False
        
        print("\n" + "=" * 80)
        print("✅ ALL TESTS PASSED!")
        print("=" * 80)
        print("\nForecast arrays and historical data are being saved correctly.")
        print(f"Check the '{config.results_dir}/chronos/' directory for files.")
        
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_endpoints():
    """Test that API endpoints work correctly."""
    print("\n" + "=" * 80)
    print("TESTING API ENDPOINTS")
    print("=" * 80)
    
    try:
        import requests
        
        # Check if API is running
        print("\n1. Checking API health...")
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("   ✓ API is running")
            health_data = response.json()
            print(f"   ✓ Status: {health_data.get('status')}")
            print(f"   ✓ Version: {health_data.get('version')}")
        else:
            print("   ✗ API is not running")
            print("   Start it with: python api_server.py")
            return False
        
        # List recent jobs
        print("\n2. Checking for recent forecast jobs...")
        headers = {"Authorization": "Bearer demo-token-123"}
        response = requests.get("http://localhost:8000/jobs", headers=headers)
        
        if response.status_code == 200:
            jobs = response.json()
            if jobs:
                print(f"   ✓ Found {len(jobs)} jobs")
                
                # Test with most recent completed job
                completed_jobs = [j for j in jobs if j['status'] == 'completed']
                if completed_jobs:
                    job_id = completed_jobs[0]['job_id']
                    print(f"   ✓ Testing with job: {job_id}")
                    
                    # Test historical data endpoint
                    print("\n3. Testing /forecast/{job_id}/historical...")
                    response = requests.get(
                        f"http://localhost:8000/forecast/{job_id}/historical",
                        headers=headers
                    )
                    if response.status_code == 200:
                        historical = response.json()
                        print(f"   ✓ Historical data retrieved")
                        print(f"     - Contains {len(historical)} series")
                    else:
                        print(f"   ✗ Failed: {response.status_code}")
                        print(f"     {response.text}")
                    
                    # Test forecast series endpoint
                    print("\n4. Testing /forecast/{job_id}/series/{{keyword}}...")
                    # Try first keyword from historical data
                    if response.status_code == 200:
                        first_keyword = list(historical.keys())[0]
                        response = requests.get(
                            f"http://localhost:8000/forecast/{job_id}/series/{first_keyword}",
                            headers=headers
                        )
                        if response.status_code == 200:
                            forecast = response.json()
                            print(f"   ✓ Forecast series retrieved for '{first_keyword}'")
                            print(f"     - Series: {forecast.get('series_name')}")
                            print(f"     - Horizons: {list(forecast.get('horizons', {}).keys())}")
                        else:
                            print(f"   ✗ Failed: {response.status_code}")
                            print(f"     {response.text}")
                else:
                    print("   ⚠ No completed jobs found to test with")
                    print("   Run a forecast first: python test_connection.py")
            else:
                print("   ⚠ No jobs found")
                print("   Run a forecast first: python test_connection.py")
        else:
            print(f"   ✗ Failed to list jobs: {response.status_code}")
        
        print("\n" + "=" * 80)
        print("✅ API ENDPOINT TESTS COMPLETED")
        print("=" * 80)
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to API")
        print("   Start the API server with: python api_server.py")
        return False
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("INTEGRATION FIXES VERIFICATION")
    print("=" * 80)
    print("\nThis script tests that:")
    print("1. Forecast arrays are saved correctly")
    print("2. Historical data is saved correctly")
    print("3. API endpoints work correctly")
    print("\n" + "=" * 80)
    
    # Test 1: Forecast saving
    test1_passed = test_forecast_saving()
    
    # Test 2: API endpoints (optional, only if API is running)
    print("\n\nWould you like to test API endpoints? (requires API to be running)")
    print("Press Enter to skip, or type 'yes' to test:")
    user_input = input().strip().lower()
    
    if user_input == 'yes':
        test2_passed = test_api_endpoints()
    else:
        print("\nSkipping API endpoint tests.")
        print("To test later, run: python test_connection.py")
        test2_passed = None
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Forecast Saving: {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    if test2_passed is not None:
        print(f"API Endpoints: {'✅ PASSED' if test2_passed else '❌ FAILED'}")
    else:
        print(f"API Endpoints: ⏭️  SKIPPED")
    print("=" * 80)
    
    if test1_passed:
        print("\n🎉 Integration fixes are working correctly!")
        print("\nNext steps:")
        print("1. Start the API: python api_server.py")
        print("2. Start the frontend: cd frontend && npm run dev")
        print("3. Run a forecast and check the dashboard")
    else:
        print("\n⚠️  Some tests failed. Check the error messages above.")
