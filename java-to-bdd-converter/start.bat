@echo off
REM ============================================================================
REM Java to BDD Converter - Start Script
REM ============================================================================
REM This script starts both the backend (Flask) and frontend (Vite) servers.
REM - Backend runs on port 5000
REM - Frontend runs on port 3000
REM ============================================================================

echo ============================================
echo   Java to BDD Converter - Starting...
echo ============================================
echo.

REM Get the directory where this script is located
set "PROJECT_DIR=%~dp0"

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python and try again.
    pause
    exit /b 1
)

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Node.js is not installed or not in PATH.
    echo Please install Node.js and try again.
    pause
    exit /b 1
)

REM ============================================================================
REM Start Backend Server
REM ============================================================================
echo [1/2] Starting Backend Server (Flask - Port 5000)...

cd /d "%PROJECT_DIR%backend"

REM Check if virtual environment exists, create if not
if not exist "venv" (
    echo      Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment and install dependencies
call venv\Scripts\activate.bat

REM Install dependencies if requirements.txt exists
if exist "requirements.txt" (
    echo      Installing Python dependencies...
    pip install -r requirements.txt -q
)

REM Start Flask server in a new window
echo      Starting Flask server...
start "Java-to-BDD Backend (Port 5000)" cmd /k "cd /d %PROJECT_DIR%backend && call venv\Scripts\activate.bat && python app.py"

REM Wait a moment for backend to start
timeout /t 3 /nobreak >nul

REM ============================================================================
REM Start Frontend Server
REM ============================================================================
echo [2/2] Starting Frontend Server (Vite - Port 3000)...

cd /d "%PROJECT_DIR%frontend"

REM Install npm dependencies if node_modules doesn't exist
if not exist "node_modules" (
    echo      Installing npm dependencies...
    call npm install
)

REM Start Vite dev server in a new window
echo      Starting Vite dev server...
start "Java-to-BDD Frontend (Port 3000)" cmd /k "cd /d %PROJECT_DIR%frontend && npm run dev"

REM ============================================================================
REM Done
REM ============================================================================
echo.
echo ============================================
echo   Servers Started Successfully!
echo ============================================
echo.
echo   Backend:  http://localhost:5000
echo   Frontend: http://localhost:3000
echo.
echo   Two new command windows have been opened.
echo   Close them to stop the servers, or use stop.bat
echo.
echo ============================================

REM Wait a moment then open the browser
timeout /t 3 /nobreak >nul
echo Opening browser...
start http://localhost:3000

echo.
echo Press any key to close this window...
pause >nul
