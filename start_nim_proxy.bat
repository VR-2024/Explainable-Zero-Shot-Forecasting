@echo off
echo ================================================================================
echo Starting NIM Proxy Server
echo ================================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist ".env" (
    echo ERROR: .env file not found
    echo Please create .env file with NVIDIA_API_KEY
    pause
    exit /b 1
)

REM Install dependencies if needed
echo Checking dependencies...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install fastapi uvicorn httpx python-dotenv
)

echo.
echo Starting proxy server on http://localhost:9000
echo Press Ctrl+C to stop
echo.
echo ================================================================================
echo.

python nim_proxy_server.py

pause
