@echo off
cd /d "%~dp0"
if not exist "..\.venv\Scripts\python.exe" (
  echo Falta preparar o ambiente. Rode antes o preparar_python.bat, na pasta principal.
  pause
  exit /b 1
)
"..\.venv\Scripts\python.exe" main.py
if errorlevel 1 pause
