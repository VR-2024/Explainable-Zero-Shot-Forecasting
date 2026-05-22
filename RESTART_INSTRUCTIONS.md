# 🔄 How to Restart Backend with Fixes

## The Problem

The backend is still running with the OLD code. You need to stop it and start it again to load the preprocessing fix.

---

## ✅ Solution: Restart the Backend

### Option 1: Use the Restart Script (Easiest)

```powershell
.\restart_backend.ps1
```

This will:
1. Stop the old backend process
2. Start a new one in a new window
3. Verify it's running

---

### Option 2: Manual Restart

#### Step 1: Stop Old Backend

Find the backend window and press `Ctrl+C` to stop it.

Or kill the process:

```powershell
# Find the process ID
netstat -ano | findstr :8000

# Kill it (replace 35212 with your PID)
taskkill /PID 35212 /F
```

#### Step 2: Wait a moment

```powershell
# Wait 2 seconds for port to be released
Start-Sleep -Seconds 2
```

#### Step 3: Start New Backend

```powershell
python api_server.py
```

---

## 🧪 Test the Fix

After restarting:

### 1. Run a New Forecast

```powershell
python test_connection.py
```

**Expected:** Should complete without "Invalid input, x is constant" error

### 2. Verify Files Created

```powershell
python test_fixes_simple.py
```

**Expected:**
```
✅ Historical data file found!
✅ Found 6 forecast file(s)!
✅ INTEGRATION FIXES VERIFIED!
```

---

## 🎯 What to Look For

### In Backend Window

After restart, you should see:
```
INFO: Started server process
INFO: Application startup complete
INFO: Uvicorn running on http://0.0.0.0:8000
```

### When Running Forecast

You should NOT see:
```
❌ Invalid input, x is constant
```

You SHOULD see:
```
✅ Forecast completed successfully
```

### In Results Directory

After successful forecast:
```
results/{job_id}/chronos/
  ├── historical_data.json  ✅ NEW
  ├── ChatGPT_forecast.json ✅ NEW
  └── ...
```

---

## 🐛 Troubleshooting

### Error: "Port 8000 already in use"

**Solution:**
```powershell
# Find and kill the process
$pid = (netstat -ano | findstr :8000 | findstr LISTENING | ForEach-Object { ($_ -split '\s+')[-1] })
taskkill /PID $pid /F

# Wait and try again
Start-Sleep -Seconds 2
python api_server.py
```

### Error: "Invalid input, x is constant" (still happening)

**Cause:** Backend not restarted, or old code cached

**Solution:**
1. Make sure you stopped the old backend completely
2. Check `src/data/preprocessing.py` has the fix (lines 120-125)
3. Clear Python cache:
   ```powershell
   Remove-Item -Recurse -Force __pycache__, src\__pycache__, src\data\__pycache__
   ```
4. Restart backend again

### Backend won't start

**Check:**
1. Is another process using port 8000?
   ```powershell
   netstat -ano | findstr :8000
   ```
2. Are there any Python errors in the window?
3. Try a different port:
   ```powershell
   python api_server.py --port 8001
   ```

---

## ✅ Success Checklist

After restarting:

- [ ] Backend starts without errors
- [ ] No "port already in use" error
- [ ] Health check works: http://localhost:8000/health
- [ ] New forecast completes successfully
- [ ] No "Invalid input, x is constant" error
- [ ] Files created in `results/{job_id}/chronos/`
- [ ] `historical_data.json` exists
- [ ] `{keyword}_forecast.json` files exist

---

## 🚀 Quick Commands

```powershell
# Stop old backend
taskkill /PID 35212 /F  # Replace with your PID

# Start new backend
python api_server.py

# Test it
python test_connection.py

# Verify fixes
python test_fixes_simple.py
```

---

## 📝 Why This is Necessary

Python loads modules into memory when the server starts. The preprocessing fix is in `src/data/preprocessing.py`, but the running backend loaded the OLD version before the fix was applied.

Restarting the backend forces Python to reload all modules, including the fixed preprocessing code.

---

**After restarting, your forecasts will work and the integration fixes will be active!** ✅
