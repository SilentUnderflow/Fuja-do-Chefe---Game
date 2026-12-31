@echo off
rem Cria o ambiente isolado usado pelas versoes 1 e 2.
cd /d "%~dp0"
if not exist ".venv" python -m venv .venv
if errorlevel 1 goto erro
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto erro
echo Tudo pronto!
pause
exit /b 0
:erro
echo Algo deu errado. O Python esta instalado?
pause
exit /b 1
