@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] Virtual environment not found: .venv
  echo Run setup first: python -m venv .venv
  pause
  exit /b 1
)

.venv\Scripts\python.exe manage.py migrate --check
if errorlevel 1 (
  echo [INFO] Applying database migrations...
  .venv\Scripts\python.exe manage.py migrate
)

.venv\Scripts\python.exe manage.py check
if errorlevel 1 (
  pause
  exit /b 1
)

start "" "http://127.0.0.1:8000/"
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
pause
