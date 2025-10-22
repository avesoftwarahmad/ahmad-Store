@echo off
echo ========================================
echo  Shoplite LLM Server Startup Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo Python found!
echo.

REM Check if requirements are installed
echo Checking dependencies...
pip show transformers >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo Dependencies not found. Installing...
    echo This may take a while on first run (downloading ~3GB model)
    echo.
    pip install -r llm_requirements.txt
    if %errorlevel% neq 0 (
        echo.
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo  Starting LLM Server...
echo ========================================
echo.
echo IMPORTANT: You will need your ngrok auth token
echo Get it from: https://dashboard.ngrok.com/get-started/your-authtoken
echo.

python llm_server_ngrok.py

pause

