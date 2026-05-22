#!/usr/bin/env python3
"""
Comprehensive System Test
Tests all endpoints, functionality, and components
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:5000"
AUTH_TOKEN = "demo-token-123"

def print_header(text):
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80)

def print_test(name, passed, details=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {name}")
    if details:
        print(f"     {details}")

def test_backend_health():
    """Test 1: Backend Health Check"""
    print_header("TEST 1: Backend Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        data = response.json()
        
        passed = response.status_code == 200 and data.get('status') == 'healthy'
        print_test("Backend Health", passed, f"Status: {data.get('status')}, Version: {data.get('version')}")
        return passed
    except Exception as e:
        print_test("Backend Health", False, f"Error: {e}")
        return False

def test_frontend_accessible():
    """Test 2: Frontend Accessibility"""
    print_header("TEST 2: Frontend Accessibility")
    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        passed = response.status_code == 200
        print_test("Frontend Loading", passed, f"Status Code: {response.status_code}")
        return passed
    except Exception as e:
        print_test("Frontend Loading", False, f"Error: {e}")
        return False

def test_create_forecast():
    """Test 3: Create Forecast Job"""
    print_header("TEST 3: Create Forecast Job")
    try:
        headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
        payload = {
            "keywords": ["ChatGPT"],
            "horizons": [6],
            "model_type": "chronos-small",
            "include_xai": True
        }
        
        response = requests.post(
            f"{BASE_URL}/forecast",
            json=payload,
            headers=headers,
            timeout=30
        )
        
        data = response.json()
        passed = response.status_code == 200 and 'job_id' in data
        
        if passed:
            print_test("Create Forecast", True, f"Job ID: {data['job_id']}")
            return data['job_id']
        else:
            print_test("Create Forecast", False, f"Response: {data}")
            return None
    except Exception as e:
        print_test("Create Forecast", False, f"Error: {e}")
        return None

def test_job_status(job_id):
    """Test 4: Job Status Monitoring"""
    print_header("TEST 4: Job Status Monitoring")
    try:
        headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
        
        max_attempts = 120  # 4 minutes max
        for attempt in range(max_attempts):
            response = requests.get(
                f"{BASE_URL}/forecast/{job_id}/status",
                headers=headers,
                timeout=10
            )
            
            data = response.json()
            status = data.get('status')
            progress = data.get('progress', 0)
            
            print(f"  Attempt {attempt + 1}: Status={status}, Progress={progress}%")
            
            if status == 'completed':
                print_test("Job Completion", True, f"Completed in {attempt + 1} attempts")
                return True
            elif status == 'failed':
                print_test("Job Completion", False, f"Job failed: {data.get('error')}")
                return False
            
            time.sleep(2)
        
        print_test("Job Completion", False, "Timeout waiting for completion")
        return False
    except Exception as e:
        print_test("Job Status", False, f"Error: {e}")
        return False

def test_forecast_results(job_id):
    """Test 5: Forecast Results Retrieval"""
    print_header("TEST 5: Forecast Results Retrieval")
    try:
        headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
        
        # Test results endpoint
        response = requests.get(
            f"{BASE_URL}/forecast/{job_id}/results",
            headers=headers,
            timeout=5
        )
        
        passed = response.status_code == 200
        print_test("Get Results", passed, f"Status: {response.status_code}")
        
        if passed:
            data = response.json()
            print(f"     Results keys: {list(data.keys())}")
        
        return passed
    except Exception as e:
        print_test("Get Results", False, f"Error: {e}")
        return False

def test_forecast_series(job_id):
    """Test 6: Forecast Series Data"""
    print_header("TEST 6: Forecast Series Data")
    try:
        headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
        
        # Try prefixed name first (new pipeline), then plain name (old pipeline)
        for keyword in ["trends__ChatGPT", "ChatGPT"]:
            response = requests.get(
                f"{BASE_URL}/forecast/{job_id}/series/{keyword}",
                headers=headers,
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                has_data = 'horizons' in data and len(data.get('horizons', {})) > 0
                print_test("Get Series Data", has_data, f"Series: {data.get('series_name')}")
                if has_data:
                    for horizon, hdata in data['horizons'].items():
                        mean_vals = hdata.get('mean', [])
                        print(f"     Horizon {horizon}: {len(mean_vals)} forecast points")
                return has_data
        
        print_test("Get Series Data", False, "Status: 404 for all keyword variants")
        return False
    except Exception as e:
        print_test("Get Series Data", False, f"Error: {e}")
        return False

def test_historical_data(job_id):
    """Test 7: Historical Data"""
    print_header("TEST 7: Historical Data")
    try:
        headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
        
        response = requests.get(
            f"{BASE_URL}/forecast/{job_id}/historical",
            headers=headers,
            timeout=5
        )
        
        passed = response.status_code == 200
        
        if passed:
            data = response.json()
            series_count = len(data)
            print_test("Get Historical Data", True, f"Found {series_count} series")
            
            for series_name, series_data in list(data.items())[:2]:
                dates = series_data.get('dates', [])
                values = series_data.get('values', [])
                print(f"     {series_name}: {len(dates)} data points")
            
            return True
        else:
            print_test("Get Historical Data", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_test("Get Historical Data", False, f"Error: {e}")
        return False

def test_visualizations(job_id):
    """Test 8: XAI Visualizations"""
    print_header("TEST 8: XAI Visualizations")
    try:
        headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
        
        response = requests.get(
            f"{BASE_URL}/forecast/{job_id}/visualizations",
            headers=headers,
            timeout=5
        )
        
        passed = response.status_code == 200
        
        if passed:
            data = response.json()
            viz_count = len(data.get('visualizations', []))
            print_test("List Visualizations", True, f"Found {viz_count} visualizations")
            
            for viz in data.get('visualizations', [])[:3]:
                print(f"     - {viz}")
            
            return True
        else:
            print_test("List Visualizations", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_test("List Visualizations", False, f"Error: {e}")
        return False

def test_list_jobs():
    """Test 9: List All Jobs"""
    print_header("TEST 9: List All Jobs")
    try:
        headers = {"Authorization": f"Bearer {AUTH_TOKEN}"}
        
        response = requests.get(
            f"{BASE_URL}/jobs",  # Fixed: was /forecast/jobs
            headers=headers,
            timeout=30
        )
        
        passed = response.status_code == 200
        
        if passed:
            data = response.json()
            # API returns list directly, not wrapped in 'jobs' key
            job_count = len(data) if isinstance(data, list) else len(data.get('jobs', []))
            print_test("List Jobs", True, f"Found {job_count} jobs")
            return True
        else:
            print_test("List Jobs", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_test("List Jobs", False, f"Error: {e}")
        return False

def test_data_refresh():
    """Test 10: Data Refresh Capability"""
    print_header("TEST 10: Data Refresh Check")
    try:
        import os
        cache_dir = "data/cache"
        
        if os.path.exists(cache_dir):
            files = os.listdir(cache_dir)
            print_test("Cache Directory", True, f"Found {len(files)} cached files")
            return True
        else:
            print_test("Cache Directory", False, "Cache directory not found")
            return False
    except Exception as e:
        print_test("Cache Directory", False, f"Error: {e}")
        return False

def run_all_tests():
    """Run all system tests"""
    print("\n" + "=" * 80)
    print("  AI ADOPTION FORECASTING SYSTEM - COMPREHENSIVE TEST")
    print("=" * 80)
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    results = {}
    
    # Test 1: Backend Health
    results['backend_health'] = test_backend_health()
    
    # Test 2: Frontend Accessibility
    results['frontend'] = test_frontend_accessible()
    
    # Test 3-8: Full Forecast Workflow
    if results['backend_health']:
        job_id = test_create_forecast()
        
        if job_id:
            results['create_forecast'] = True
            results['job_status'] = test_job_status(job_id)
            
            if results['job_status']:
                results['forecast_results'] = test_forecast_results(job_id)
                results['forecast_series'] = test_forecast_series(job_id)
                results['historical_data'] = test_historical_data(job_id)
                results['visualizations'] = test_visualizations(job_id)
            else:
                results['forecast_results'] = False
                results['forecast_series'] = False
                results['historical_data'] = False
                results['visualizations'] = False
        else:
            results['create_forecast'] = False
            results['job_status'] = False
            results['forecast_results'] = False
            results['forecast_series'] = False
            results['historical_data'] = False
            results['visualizations'] = False
    
    # Test 9: List Jobs
    results['list_jobs'] = test_list_jobs()
    
    # Test 10: Data Refresh
    results['data_refresh'] = test_data_refresh()
    
    # Summary
    print_header("TEST SUMMARY")
    
    total_tests = len(results)
    passed_tests = sum(1 for v in results.values() if v)
    failed_tests = total_tests - passed_tests
    
    print(f"\nTotal Tests: {total_tests}")
    print(f"✅ Passed: {passed_tests}")
    print(f"❌ Failed: {failed_tests}")
    print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    print("\nDetailed Results:")
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    print("\n" + "=" * 80)
    
    if failed_tests == 0:
        print("🎉 ALL TESTS PASSED! System is fully operational.")
    else:
        print(f"⚠️  {failed_tests} test(s) failed. Review the details above.")
    
    print("=" * 80 + "\n")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
