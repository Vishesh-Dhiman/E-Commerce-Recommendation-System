@echo off
REM EMobiles - Complete Startup Guide (Windows)

echo.
echo ====================================
echo   EMobiles E-Commerce Startup
echo ====================================
echo.

REM Step 1: Verify data and dependencies
echo 1. Verifying setup...
python verify.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Verification failed
    pause
    exit /b 1
)

REM Step 2: Run the all-in-one startup script
echo.
echo 2. Starting EMobiles via start.py...
echo.
python start.py

REM Keep window open on exit
pause
