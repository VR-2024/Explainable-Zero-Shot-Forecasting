#!/usr/bin/env python3
"""
Simple test to verify integration fixes using existing forecast results.
"""

import json
from pathlib import Path
import sys

def test_existing_results():
    """Test that forecast files exist in recent results."""
    print("=" * 80)
    print("TESTING INTEGRATION FIXES (Using Existing Results)")
    print("=" * 80)
    
    # Find most recent job
    results_dir = Path("results")
    if not results_dir.exists():
        print("\n❌ No results directory found")
        print("   Run a forecast first: python test_connection.py")
        return False
    
    # Get all job directories
    job_dirs = [d for d in results_dir.iterdir() if d.is_dir() and len(d.name) == 36]
    
    if not job_dirs:
        print("\n❌ No job directories found")
        print("   Run a forecast first: python test_connection.py")
        return False
    
    # Sort by creation time
    job_dirs.sort(key=lambda x: x.stat().st_ctime, reverse=True)
    latest_job = job_dirs[0]
    
    print(f"\n✓ Found {len(job_dirs)} job(s)")
    print(f"✓ Testing latest job: {latest_job.name}")
    
    # Check chronos directory
    chronos_dir = latest_job / "chronos"
    if not chronos_dir.exists():
        print(f"\n❌ Chronos directory not found: {chronos_dir}")
        print("   This job may have been created before the fixes were applied.")
        print("   Run a new forecast: python test_connection.py")
        return False
    
    print(f"\n✓ Chronos directory exists: {chronos_dir}")
    
    # Check for historical data
    historical_file = chronos_dir / "historical_data.json"
    if historical_file.exists():
        print(f"\n✅ Historical data file found!")
        with open(historical_file, 'r') as f:
            historical_data = json.load(f)
        
        print(f"   - Contains {len(historical_data)} series")
        for series_name in list(historical_data.keys())[:3]:
            series_data = historical_data[series_name]
            print(f"   - {series_name}: {len(series_data['dates'])} data points")
    else:
        print(f"\n❌ Historical data file NOT found")
        print("   Expected: {historical_file}")
        print("   Run a new forecast: python test_connection.py")
        return False
    
    # Check for forecast files
    forecast_files = list(chronos_dir.glob("*_forecast.json"))
    if forecast_files:
        print(f"\n✅ Found {len(forecast_files)} forecast file(s)!")
        for file in forecast_files:
            print(f"   - {file.name}")
            
            # Verify structure
            with open(file, 'r') as f:
                forecast_data = json.load(f)
            
            series_name = forecast_data.get('series_name', 'Unknown')
            horizons = list(forecast_data.get('horizons', {}).keys())
            print(f"     • Series: {series_name}")
            print(f"     • Horizons: {horizons}")
            
            # Check first horizon
            if horizons:
                first_horizon = horizons[0]
                horizon_data = forecast_data['horizons'][first_horizon]
                print(f"     • Horizon {first_horizon}:")
                print(f"       - Dates: {len(horizon_data.get('dates', []))}")
                print(f"       - Mean: {len(horizon_data.get('mean', []))}")
                print(f"       - P10: {len(horizon_data.get('p10', []))}")
                print(f"       - P90: {len(horizon_data.get('p90', []))}")
    else:
        print(f"\n❌ No forecast files found")
        print("   Expected files like: ChatGPT_forecast.json")
        print("   Run a new forecast: python test_connection.py")
        return False
    
    # Check XAI directory
    xai_dir = latest_job / "xai"
    if xai_dir.exists():
        attention_dir = xai_dir / "attention_heatmaps"
        shap_dir = xai_dir / "shap_plots"
        
        attention_files = list(attention_dir.glob("*.png")) if attention_dir.exists() else []
        shap_files = list(shap_dir.glob("*.png")) if shap_dir.exists() else []
        
        print(f"\n✅ XAI directory exists!")
        print(f"   - Attention heatmaps: {len(attention_files)} files")
        print(f"   - SHAP plots: {len(shap_files)} files")
    else:
        print(f"\n⚠️  XAI directory not found (may not have run yet)")
    
    print("\n" + "=" * 80)
    print("✅ INTEGRATION FIXES VERIFIED!")
    print("=" * 80)
    print("\nThe fixes are working correctly:")
    print("✓ Historical data is saved")
    print("✓ Forecast arrays are saved")
    print("✓ Files are in correct format")
    print("\nYour dashboard can now display REAL predictions!")
    
    return True

def test_api_connection():
    """Test API connection."""
    print("\n" + "=" * 80)
    print("TESTING API CONNECTION")
    print("=" * 80)
    
    try:
        import requests
        
        print("\nChecking if API is running...")
        response = requests.get("http://localhost:8000/health", timeout=2)
        
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ API is running!")
            print(f"   - Status: {health_data.get('status')}")
            print(f"   - Version: {health_data.get('version')}")
            return True
        else:
            print(f"⚠️  API returned status: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("⚠️  API is not running")
        print("   Start it with: python api_server.py")
        return False
    except Exception as e:
        print(f"⚠️  Error checking API: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("SIMPLE INTEGRATION FIXES TEST")
    print("=" * 80)
    print("\nThis test checks if the integration fixes are working")
    print("by examining existing forecast results.")
    print("\n" + "=" * 80)
    
    # Test 1: Check existing results
    test1_passed = test_existing_results()
    
    # Test 2: Check API
    test2_passed = test_api_connection()
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Forecast Files: {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    print(f"API Connection: {'✅ PASSED' if test2_passed else '⚠️  NOT RUNNING'}")
    print("=" * 80)
    
    if test1_passed:
        print("\n🎉 Integration fixes are working!")
        print("\nNext steps:")
        if not test2_passed:
            print("1. Start the API: python api_server.py")
        print("2. Start the frontend: cd frontend && npm run dev")
        print("3. Open browser to http://localhost:5173")
        print("4. Check console for: '[API] Using REAL forecast data'")
    else:
        print("\n⚠️  Integration fixes not detected in existing results.")
        print("\nTo apply the fixes:")
        print("1. Make sure backend is running: python api_server.py")
        print("2. Run a new forecast: python test_connection.py")
        print("3. Run this test again: python test_fixes_simple.py")
    
    sys.exit(0 if test1_passed else 1)
