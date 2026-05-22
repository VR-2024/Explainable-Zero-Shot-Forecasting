# 🪟 Windows Commands Guide

## Quick Test Commands (Copy-Paste Ready)

### Test 1: Run Integration Test
```powershell
python test_integration_fixes.py
```

### Test 2: Start Backend
```powershell
# Open a new PowerShell window
python api_server.py
```

### Test 3: Run a Forecast (in another window)
```powershell
python test_connection.py
```

### Test 4: Check Created Files
```powershell
# List all job directories
Get-ChildItem results -Directory

# Check a specific job (replace with actual job ID)
Get-ChildItem results\{job_id}\chronos

# Example:
Get-ChildItem results\0114ffb5-c6f5-4319-8a15-bf249ea48b9f\chronos
```

### Test 5: Start Frontend (in another window)
```powershell
cd frontend
npm run dev
```

---

## Step-by-Step Testing

### Step 1: Test the Fixes
```powershell
python test_integration_fixes.py
```

**Expected Output:**
```
✓ Historical data saved
✓ Found 6 forecast files
✅ ALL TESTS PASSED!
```

---

### Step 2: Start Backend

**Open PowerShell Window 1:**
```powershell
python api_server.py
```

**Expected Output:**
```
INFO: Started server process
INFO: Uvicorn running on http://0.0.0.0:8000
```

**Keep this window open!**

---

### Step 3: Run a Forecast

**Open PowerShell Window 2:**
```powershell
python test_connection.py
```

**Expected Output:**
```
✅ Backend is healthy
✅ Job created: abc123-def456-...
✅ Forecast completed successfully
```

**Copy the Job ID from the output!**

---

### Step 4: Check Files Created

**In PowerShell Window 2:**
```powershell
# Replace {job_id} with the actual ID from Step 3
$jobId = "abc123-def456-..."  # Paste your job ID here

# Check chronos directory
Get-ChildItem "results\$jobId\chronos"

# View historical data
Get-Content "results\$jobId\chronos\historical_data.json" | ConvertFrom-Json | ConvertTo-Json -Depth 10

# View a forecast file
Get-Content "results\$jobId\chronos\ChatGPT_forecast.json" | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

**Expected Files:**
- `historical_data.json`
- `ChatGPT_forecast.json`
- `artificial_intelligence_forecast.json`
- `machine_learning_forecast.json`

---

### Step 5: Test API Endpoints

**In PowerShell Window 2:**
```powershell
# Set your job ID
$jobId = "abc123-def456-..."  # Paste your job ID here

# Test historical data endpoint
Invoke-RestMethod -Uri "http://localhost:8000/forecast/$jobId/historical" `
  -Headers @{"Authorization"="Bearer demo-token-123"} | ConvertTo-Json -Depth 10

# Test forecast series endpoint
Invoke-RestMethod -Uri "http://localhost:8000/forecast/$jobId/series/ChatGPT" `
  -Headers @{"Authorization"="Bearer demo-token-123"} | ConvertTo-Json -Depth 10
```

**Expected:** JSON data with dates, values, and forecasts

---

### Step 6: Start Frontend

**Open PowerShell Window 3:**
```powershell
cd frontend
npm run dev
```

**Expected Output:**
```
VITE ready in XXX ms
Local: http://localhost:5173/
```

---

### Step 7: Test Dashboard

1. Open browser to: http://localhost:5173
2. Press F12 to open Developer Console
3. Click "Console" tab
4. Run a forecast in the dashboard
5. Watch for these logs:

**Expected Console Logs:**
```
[API] Transforming results for keyword: ChatGPT
[API] Using REAL forecast data from backend
[API] Using REAL historical data from backend
[API] Transformed data: {
  historical: 60,
  forecast: 6,
  usingRealForecast: true,
  usingRealHistorical: true
}
```

---

## Useful PowerShell Commands

### Check Running Processes
```powershell
# Check if backend is running
Get-Process python | Where-Object {$_.MainWindowTitle -like "*api_server*"}

# Check if Node is running (frontend)
Get-Process node
```

### Stop Processes
```powershell
# Stop backend (Ctrl+C in the window, or:)
Stop-Process -Name python -Force

# Stop frontend (Ctrl+C in the window, or:)
Stop-Process -Name node -Force
```

### View Logs
```powershell
# View API logs
Get-Content logs\api.log -Tail 50

# View pipeline logs
Get-Content pipeline.log -Tail 50

# Follow logs in real-time
Get-Content logs\api.log -Wait -Tail 20
```

### Clean Up Test Results
```powershell
# Remove test results
Remove-Item test_results -Recurse -Force

# Remove specific job results
Remove-Item "results\{job_id}" -Recurse -Force
```

### List All Jobs
```powershell
# List all job directories with creation time
Get-ChildItem results -Directory | 
  Select-Object Name, CreationTime | 
  Sort-Object CreationTime -Descending
```

### Find Latest Job
```powershell
# Get the most recent job ID
$latestJob = Get-ChildItem results -Directory | 
  Sort-Object CreationTime -Descending | 
  Select-Object -First 1

Write-Host "Latest Job ID: $($latestJob.Name)"

# Check its files
Get-ChildItem "results\$($latestJob.Name)\chronos"
```

---

## Quick Verification Script

Save this as `verify.ps1`:

```powershell
# Quick verification script
Write-Host "=== Integration Fixes Verification ===" -ForegroundColor Cyan

# 1. Check if backend is running
Write-Host "`n1. Checking backend..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health"
    Write-Host "   ✓ Backend is running" -ForegroundColor Green
    Write-Host "   Version: $($health.version)" -ForegroundColor Gray
} catch {
    Write-Host "   ✗ Backend is NOT running" -ForegroundColor Red
    Write-Host "   Start it with: python api_server.py" -ForegroundColor Gray
}

# 2. Check for recent jobs
Write-Host "`n2. Checking for jobs..." -ForegroundColor Yellow
$jobs = Get-ChildItem results -Directory -ErrorAction SilentlyContinue
if ($jobs) {
    Write-Host "   ✓ Found $($jobs.Count) jobs" -ForegroundColor Green
    $latest = $jobs | Sort-Object CreationTime -Descending | Select-Object -First 1
    Write-Host "   Latest: $($latest.Name)" -ForegroundColor Gray
    
    # 3. Check forecast files
    Write-Host "`n3. Checking forecast files..." -ForegroundColor Yellow
    $chronosDir = "results\$($latest.Name)\chronos"
    if (Test-Path $chronosDir) {
        $files = Get-ChildItem $chronosDir -File
        Write-Host "   ✓ Found $($files.Count) files in chronos directory" -ForegroundColor Green
        foreach ($file in $files) {
            Write-Host "     - $($file.Name)" -ForegroundColor Gray
        }
    } else {
        Write-Host "   ✗ Chronos directory not found" -ForegroundColor Red
    }
} else {
    Write-Host "   ⚠ No jobs found" -ForegroundColor Yellow
    Write-Host "   Run a forecast with: python test_connection.py" -ForegroundColor Gray
}

Write-Host "`n=== Verification Complete ===" -ForegroundColor Cyan
```

**Run it:**
```powershell
.\verify.ps1
```

---

## Troubleshooting

### Error: "Cannot run script"

**Problem:** PowerShell execution policy

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Error: "Port already in use"

**Problem:** Backend already running

**Solution:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual number)
taskkill /PID <PID> /F
```

### Error: "Module not found"

**Problem:** Missing Python packages

**Solution:**
```powershell
pip install -r requirements.txt
```

### Error: "npm: command not found"

**Problem:** Node.js not installed

**Solution:**
1. Download Node.js from https://nodejs.org/
2. Install it
3. Restart PowerShell
4. Try again

---

## Summary

**Three Windows to Open:**

1. **Window 1:** Backend
   ```powershell
   python api_server.py
   ```

2. **Window 2:** Testing/Commands
   ```powershell
   python test_connection.py
   # Check files, test API, etc.
   ```

3. **Window 3:** Frontend
   ```powershell
   cd frontend
   npm run dev
   ```

**Browser:** http://localhost:5173 (with F12 console open)

---

**Your integration fixes are ready to test on Windows!** 🪟✅
