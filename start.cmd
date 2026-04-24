@echo off
cd /d "%~dp0"
title RCB Ticket Monitor

:: ── Step 1: Create virtual environment if it doesn't exist ──────────────────
if not exist ".venv\Scripts\activate.bat" (
    echo [SETUP] Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment. Is Python installed?
        pause
        exit /b 1
    )
    echo [SETUP] Virtual environment created.
)

:: ── Step 2: Activate virtual environment ────────────────────────────────────
call .venv\Scripts\activate.bat

:: ── Step 3: Install / update dependencies from requirements.txt ─────────────
echo [SETUP] Installing dependencies from requirements.txt...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] pip install failed.
    pause
    exit /b 1
)

:: ── Step 4: Install Playwright Chromium binary if not already present ────────
python -m playwright install chromium
if errorlevel 1 (
    echo [ERROR] Playwright browser install failed.
    pause
    exit /b 1
)

:: ── Step 5: Run the monitor ──────────────────────────────────────────────────
echo.
echo [START] Launching monitor...
echo.
python monitor.py
pause
