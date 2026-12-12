@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Follow the Sozly Windows setup in PORTABLE.md first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" portable.py
if errorlevel 1 pause
