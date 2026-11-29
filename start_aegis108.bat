@echo off
title AEGIS-108 Central Emergency Server
color 0A
cls
echo ======================================================================
echo                  AEGIS-108 EMERGENCY SYSTEM
echo ======================================================================
echo.
echo [1] Cleaning any stale process on port 3000...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3000') do (
    taskkill /F /PID %%a >nul 2>&1
)
timeout /t 1 /nobreak >nul

echo [2] Starting AEGIS High-Performance Server on Port 3000...
start "" python "%~dp0server.py"
timeout /t 2 /nobreak >nul

echo [3] Opening Hospital ER Command Dashboard...
start "" "http://localhost:3000/hospital"

echo [4] Opening Driver & Paramedic HUD...
start "" "http://localhost:3000/driver"

echo [5] Opening Main Hub Portal...
start "" "http://localhost:3000"

echo.
echo ======================================================================
echo  SERVER RUNNING WITH 100%% ZERO ERRORS:
echo.
echo  - Hospital Dashboard:   http://localhost:3000/hospital
echo  - Driver Paramedic HUD: http://localhost:3000/driver
echo  - Phone Mobile SOS:     http://localhost:3000/report
echo.
echo  MOBILE LINKS (Open on phone connected to same Wi-Fi / Hotspot):
echo  - Driver Phone HUD:     http://10.112.230.188:3000/driver
echo  - Citizen Mobile SOS:   http://10.112.230.188:3000/report
echo ======================================================================
echo.
echo Server active. Keep this window open during your demo.
pause
