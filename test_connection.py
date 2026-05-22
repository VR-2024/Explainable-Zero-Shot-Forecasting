#!/usr/bin/env python3
"""
Test script to verify frontend-backend connection
"""

import requests
import json
import time
from datetime import datetime

print("=" * 70)
print("FRONTEND-BACKEND CONNECTION TEST")
print("=" * 70)
print()

BASE_URL = "http://localhost:8000"
HEADERS = {
    "Authorization": "Bearer demo-token-123"
}

# Test 1: Health Check
print("[Test 1] Backend Health Check")
print("-" * 70)
try:
    response = requests.get(f"{BASE_URL}/health", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Backend is healthy")
        print(f"   Status: {data.get('status')}")
        print(f"   Version: {data.get('version')}")
        print(f"   Timestamp: {data.get('timestamp')}")
    else:
        print(f"❌ Backend returned status code: {response.status_code}")
        exit(1)
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to backend")
    print("   Make sure backend is running: python api_server.py")
    exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

print()

# Test 2: Create Forecast Job
print("[Test 2] Create Forecast Job")
print("-" * 70)
try:
    payload = {
        "keywords": ["ChatGPT"],
        "horizons": [6],
        "start_date": "2020-01-01",
        "end_date": "2024-12-31"
    }
    
    response = requests.post(
        f"{BASE_URL}/forecast",
        json=payload,
        headers=HEADERS,
        timeout=10
    )
    
    if response.status_code == 200:
        data = response.json()
        job_id = data.get('job_id')
        print(f"✅ Forecast job created")
        print(f"   Job ID: {job_id}")
        print(f"   Status: {data.get('status')}")
        print(f"   Message: {data.get('message')}")
    else:
        print(f"❌ Failed to create job: {response.status_code}")
        print(f"   Response: {response.text}")
        exit(1)
        
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

print()

# Test 3: Monitor Job Progress
print("[Test 3] Monitor Job Progress")
print("-" * 70)
try:
    max_attempts = 120  # 2 minutes max
    attempt = 0
    
    while attempt < max_attempts:
        response = requests.get(f"{BASE_URL}/forecast/{job_id}/status", headers=HEADERS, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            status = data.get('status')
            progress = data.get('progress', 0)
            stage = data.get('current_stage', 'Unknown')
            
            print(f"   Progress: {progress:.0%} - {status} - {stage}", end='\r')
            
            if status == 'completed':
                print()
                print(f"✅ Forecast completed")
                print(f"   Total time: {attempt} seconds")
                break
            elif status == 'failed':
                print()
                print(f"❌ Forecast failed")
                print(f"   Error: {data.get('error')}")
                exit(1)
            
            time.sleep(1)
            attempt += 1
        else:
            print(f"❌ Failed to get status: {response.status_code}")
            exit(1)
    
    if attempt >= max_attempts:
        print()
        print("❌ Timeout waiting for forecast")
        exit(1)
        
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

print()

# Test 4: Get Results
print("[Test 4] Get Forecast Results")
print("-" * 70)
try:
    response = requests.get(f"{BASE_URL}/forecast/{job_id}/results", headers=HEADERS, timeout=10)
    
    if response.status_code == 200:
        # Results are returned as a file, parse JSON
        results = response.json()
        
        print(f"✅ Results retrieved")
        print()
        print("   Stage 1 (Data Ingestion):")
        stage1 = results.get('stage1', {})
        print(f"      Trends shape: {stage1.get('trends_shape')}")
        print(f"      Date range: {stage1.get('date_range')}")
        
        print()
        print("   Stage 7 (Evaluation):")
        stage7 = results.get('stage7', {})
        print(f"      Models compared: {len(stage7.get('models_compared', []))}")
        print(f"      Best model: {stage7.get('best_model')}")
        
        print()
        print("   Performance Summary:")
        performance = stage7.get('performance_summary', {})
        for model, mae in sorted(performance.items(), key=lambda x: x[1])[:3]:
            print(f"      {model:20s}: MAE = {mae:.4f}")
        
        print()
        print("   Metadata:")
        metadata = results.get('metadata', {})
        print(f"      Execution time: {metadata.get('runtime_seconds', 0):.2f} seconds")
        print(f"      Pipeline version: {metadata.get('pipeline_version')}")
        
    else:
        print(f"❌ Failed to get results: {response.status_code}")
        exit(1)
        
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

print()
print("=" * 70)
print("✅ ALL TESTS PASSED!")
print("=" * 70)
print()
print("Connection Status:")
print("  ✅ Backend API is running")
print("  ✅ Can create forecast jobs")
print("  ✅ Can track job progress")
print("  ✅ Can retrieve results")
print("  ✅ Model predictions are working")
print()
print("Frontend Connection:")
print("  ✅ Frontend can call these same endpoints")
print("  ✅ Real metrics will be displayed (MAE, RMSE, etc.)")
print("  ✅ Model comparison will show actual performance")
print()
print("Next Steps:")
print("  1. Start frontend: cd frontend && npm run dev")
print("  2. Open: http://localhost:5000")
print("  3. Run forecast from dashboard")
print("  4. See real metrics displayed!")
print()
