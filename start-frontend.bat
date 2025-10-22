@echo off
echo ========================================
echo  Shoplite Frontend Startup Script
echo ========================================
echo.

cd apps\storefront

REM Check if node_modules exists
if not exist "node_modules\" (
    echo Installing dependencies...
    call npm install
    if %errorlevel% neq 0 (
        echo.
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

echo.
echo Starting frontend development server...
echo The app will open at http://localhost:5173
echo.

call npm run dev

pause

