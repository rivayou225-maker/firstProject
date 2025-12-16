@echo off
REM ============================================================================
REM Java to BDD Converter - Stop Script
REM ============================================================================
REM This script stops both the backend (Flask) and frontend (Vite) servers.
REM It kills processes running on ports 5000 and 3000.
REM ============================================================================

echo ============================================
echo   Java to BDD Converter - Stopping...
echo ============================================
echo.

REM ============================================================================
REM Stop Backend Server (Port 5000)
REM ============================================================================
echo [1/2] Stopping Backend Server (Port 5000)...

REM Find and kill process on port 5000
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000 ^| findstr LISTENING') do (
    echo      Killing process with PID: %%a
    taskkill /PID %%a /F >nul 2>nul
)

REM Also kill any Python processes running app.py
taskkill /FI "WINDOWTITLE eq Java-to-BDD Backend*" /F >nul 2>nul

echo      Backend server stopped.

REM ============================================================================
REM Stop Frontend Server (Port 3000)
REM ============================================================================
echo [2/2] Stopping Frontend Server (Port 3000)...

REM Find and kill process on port 3000
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :3000 ^| findstr LISTENING') do (
    echo      Killing process with PID: %%a
    taskkill /PID %%a /F >nul 2>nul
)

REM Also kill any Node processes running the dev server
taskkill /FI "WINDOWTITLE eq Java-to-BDD Frontend*" /F >nul 2>nul

echo      Frontend server stopped.

REM ============================================================================
REM Done
REM ============================================================================
echo.
echo ============================================
echo   All Servers Stopped Successfully!
echo ============================================
echo.
echo Press any key to close this window...
pause >nul
