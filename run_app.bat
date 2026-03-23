@echo off
echo [SKT Roaming Insight Explorer]
echo Starting backend server...
echo.
echo Please keep this window open while using the tool.
echo If the browser doesn't open automatically, visit: http://localhost:8000
echo.

:: Start server in current window (or use 'start' to pop a new one)
:: Using start to keep the server separate so this script can launch browser and exit
start "RoamInsight Backend" python server.py

:: Wait for server to initialize
timeout /t 2 >nul

:: Open Browser
start http://localhost:8000
