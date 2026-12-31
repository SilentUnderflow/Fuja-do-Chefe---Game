@echo off
rem Abre o jogo. Se a sua Godot estiver em outro lugar, crie a variavel GODOT com o caminho dela.
if not defined GODOT set "GODOT=%USERPROFILE%\Godot\4.8\Godot_v4.8-stable_win64.exe"
if not exist "%GODOT%" (
  echo Nao achei a Godot em "%GODOT%"
  echo Baixe a versao 4.8 em https://godotengine.org/download
  pause
  exit /b 1
)
rem Na primeira vez, prepara as imagens e os sons.
if not exist "%~dp0.godot\imported" "%GODOT%" --headless --path "%~dp0." --import
"%GODOT%" --path "%~dp0." %*
if errorlevel 1 pause
