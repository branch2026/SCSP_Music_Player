@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
python "engine\bgm_research_gui.py"
if errorlevel 1 pause
