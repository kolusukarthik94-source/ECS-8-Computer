@echo off
setlocal
cd /d "%~dp0"

where python3 >nul 2>nul
if errorlevel 1 (
    echo Python 3 was not found on PATH.
    pause
    exit /b 1
)

if not exist "ui\dist\index.html" (
    echo Building the web UI for the first time...
    pushd ui
    call npm install
    call npm run build
    popd
)

powershell -NoProfile -Command "if (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }"
if errorlevel 1 (
    echo Starting the ECS-8 server...
    start "ECS-8 Server" cmd /k python3 -m uvicorn server:app --port 8000
    ping -n 5 127.0.0.1 >nul
)

echo Opening the ECS-8 dashboard...
start "" "http://127.0.0.1:8000"
