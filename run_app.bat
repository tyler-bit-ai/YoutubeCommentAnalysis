@echo off
echo [SKT Roaming Insight Explorer]
echo Starting backend server...
echo.
echo Please keep this window open while using the tool.
echo If the browser doesn't open automatically, visit: http://localhost:8000
echo.

for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
    echo Port 8000 is already in use by PID %%a.
    echo Stop the existing server first, then run this script again.
    pause
    exit /b 1
)

start "RoamInsight Backend" python server.py

:: Wait for server to initialize
timeout /t 2 >nul

:: Open Browser
start http://localhost:8000
