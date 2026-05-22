# Restart Backend Script
# This script stops the old backend and starts a new one with the fixes

Write-Host "=" * 80 -ForegroundColor Cyan
Write-Host "RESTARTING BACKEND WITH FIXES" -ForegroundColor Cyan
Write-Host "=" * 80 -ForegroundColor Cyan

# Step 1: Find and stop old backend process
Write-Host "`n1. Stopping old backend process..." -ForegroundColor Yellow

# Find process using port 8000
$portInfo = netstat -ano | findstr :8000 | findstr LISTENING
if ($portInfo) {
    $pid = ($portInfo -split '\s+')[-1]
    Write-Host "   Found process on port 8000: PID $pid" -ForegroundColor Gray
    
    try {
        Stop-Process -Id $pid -Force
        Write-Host "   ✓ Stopped old backend process" -ForegroundColor Green
        Start-Sleep -Seconds 2
    } catch {
        Write-Host "   ✗ Could not stop process: $_" -ForegroundColor Red
        Write-Host "   Please close the backend window manually (Ctrl+C)" -ForegroundColor Yellow
        exit 1
    }
} else {
    Write-Host "   No backend process found on port 8000" -ForegroundColor Gray
}

# Step 2: Verify port is free
Write-Host "`n2. Verifying port 8000 is free..." -ForegroundColor Yellow
Start-Sleep -Seconds 1

$portCheck = netstat -ano | findstr :8000 | findstr LISTENING
if ($portCheck) {
    Write-Host "   ✗ Port 8000 is still in use" -ForegroundColor Red
    Write-Host "   Please wait a moment and try again" -ForegroundColor Yellow
    exit 1
} else {
    Write-Host "   ✓ Port 8000 is free" -ForegroundColor Green
}

# Step 3: Start new backend
Write-Host "`n3. Starting new backend with fixes..." -ForegroundColor Yellow
Write-Host "   This will open in a new window" -ForegroundColor Gray

Start-Process powershell -ArgumentList "-NoExit", "-Command", "python api_server.py"

Write-Host "   ✓ Backend starting in new window" -ForegroundColor Green

# Step 4: Wait for backend to start
Write-Host "`n4. Waiting for backend to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Check if backend is responding
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 5
    Write-Host "   ✓ Backend is running!" -ForegroundColor Green
    Write-Host "   Status: $($response.status)" -ForegroundColor Gray
    Write-Host "   Version: $($response.version)" -ForegroundColor Gray
} catch {
    Write-Host "   ⚠ Backend may still be starting..." -ForegroundColor Yellow
    Write-Host "   Check the new window for startup messages" -ForegroundColor Gray
}

Write-Host "`n" + "=" * 80 -ForegroundColor Cyan
Write-Host "BACKEND RESTART COMPLETE" -ForegroundColor Cyan
Write-Host "=" * 80 -ForegroundColor Cyan

Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "1. Check the new backend window for any errors" -ForegroundColor White
Write-Host "2. Run a new forecast: python test_connection.py" -ForegroundColor White
Write-Host "3. Verify fixes: python test_fixes_simple.py" -ForegroundColor White

Write-Host "`nPress any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
