@echo off
echo ================================================================================
echo Starting NIM Proxy Server (Node.js)
echo ================================================================================
echo.

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

echo Starting proxy server on http://localhost:9000
echo Press Ctrl+C to stop
echo.
echo ================================================================================
echo.

node nim-proxy.mjs

pause
