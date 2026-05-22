@echo off
echo ========================================
echo AI Adoption Forecasting Dashboard
echo Starting Backend + Frontend
echo ========================================
echo.

REM Create logs directory if it doesn't exist
if not exist "logs" mkdir logs

REM Start backend in new window
echo [1/2] Starting Backend API Server...
start "Backend API" cmd /k "python api_server.py"
timeout /t 3 /nobreak >nul

REM Start frontend in new window
echo [2/2] Starting Frontend Dashboard...
start "Frontend Dashboard" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo Servers Starting...
echo ========================================
echo.
echo Backend API:  http://localhost:8000
echo API Docs:     http://localhost:8000/docs
echo Frontend:     http://localhost:5000
echo.
echo Press any key to stop all servers...
pause >nul

REM Kill processes
taskkill /FI "WindowTitle eq Backend API*" /F >nul 2>&1
taskkill /FI "WindowTitle eq Frontend Dashboard*" /F >nul 2>&1

echo.
echo All servers stopped.
pause
