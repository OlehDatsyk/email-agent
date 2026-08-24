@echo off
REM ===========================================================================
REM  Email Agent - Windows startup script
REM  Double-click this file to set up and launch the app. Safe to run
REM  multiple times: it only creates things that do not already exist.
REM ===========================================================================

setlocal enabledelayedexpansion
title Email Agent
cd /d "%~dp0"

echo.
echo =======================================================
echo   Email Agent - starting up (Was made by Oleh Datsyk)
echo =======================================================
echo.

REM ---------------------------------------------------------------------
REM 1. Check Python is installed
REM ---------------------------------------------------------------------
echo [1/6] Checking for Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo ERROR: Python was not found on your system.
    echo Please install Python 3.12 or later from https://www.python.org/downloads/
    echo IMPORTANT: during installation, check the box that says
    echo            "Add Python to PATH".
    echo.
    echo See INSTRUCTION.md for a full step-by-step guide.
    echo.
    pause
    exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PY_VERSION=%%v
echo       Found Python %PY_VERSION%

REM ---------------------------------------------------------------------
REM 2. Create the virtual environment if it does not exist
REM ---------------------------------------------------------------------
echo [2/6] Checking for virtual environment...
if not exist ".venv\Scripts\activate.bat" (
    echo       No virtual environment found. Creating one now...
    python -m venv .venv
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to create the virtual environment.
        pause
        exit /b 1
    )
    echo       Virtual environment created at .venv
) else (
    echo       Virtual environment already exists.
)

REM ---------------------------------------------------------------------
REM 3. Activate the virtual environment
REM ---------------------------------------------------------------------
echo [3/6] Activating virtual environment...
call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo.
    echo ERROR: Failed to activate the virtual environment.
    pause
    exit /b 1
)

REM ---------------------------------------------------------------------
REM 4. Install dependencies if missing
REM ---------------------------------------------------------------------
echo [4/6] Checking dependencies...
python -c "import fastapi, uvicorn, openai, pydantic" >nul 2>nul
if errorlevel 1 (
    echo       Installing dependencies from requirements.txt ...
    echo       ^(this can take a minute the first time^)
    python -m pip install --upgrade pip >nul
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to install dependencies. Check your internet connection.
        pause
        exit /b 1
    )
) else (
    echo       Dependencies already installed.
)

REM ---------------------------------------------------------------------
REM 5. Verify the .env file exists
REM ---------------------------------------------------------------------
echo [5/6] Checking configuration...
if not exist ".env" (
    echo       No .env file found. Creating one from .env.example ...
    copy ".env.example" ".env" >nul
    echo.
    echo   -----------------------------------------------------------
    echo   IMPORTANT: Open the new ".env" file in VS Code and paste in
    echo   your OpenAI API key (OPENAI_API_KEY=...).
    echo   See INSTRUCTION.md, section "Obtaining API keys", for help.
    echo   -----------------------------------------------------------
    echo.
)

findstr /C:"OPENAI_API_KEY=sk-your-api-key-here" ".env" >nul 2>nul
if not errorlevel 1 (
    echo.
    echo   -----------------------------------------------------------
    echo   WARNING: Your .env file still has the placeholder API key.
    echo   The dashboard will open, but agent features (drafting,
    echo   replying, summarizing, etc.^) will not work until you add
    echo   a real OpenAI API key to the .env file.
    echo   -----------------------------------------------------------
    echo.
)

REM ---------------------------------------------------------------------
REM 6. Launch the application
REM ---------------------------------------------------------------------
echo [6/6] Starting the Email Agent server...
echo.
echo ===========================================================
echo   The app will open at:  http://127.0.0.1:8000
echo   Press CTRL+C in this window to stop the server.
echo ===========================================================
echo.

start "" http://127.0.0.1:8000
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

if errorlevel 1 (
    echo.
    echo ===========================================================
    echo   The server stopped with an error. Scroll up to see the
    echo   details, or check INSTRUCTION.md's Troubleshooting section.
    echo ===========================================================
    pause
    exit /b 1
)

pause
