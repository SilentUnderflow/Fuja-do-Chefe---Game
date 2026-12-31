@echo off
rem Abre o projeto no editor visual da Godot.
if not defined GODOT set "GODOT=%USERPROFILE%\Godot\4.8\Godot_v4.8-stable_win64.exe"
start "" "%GODOT%" --path "%~dp0." --editor
