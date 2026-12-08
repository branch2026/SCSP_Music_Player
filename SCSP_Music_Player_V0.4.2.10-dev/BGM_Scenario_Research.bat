@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
if exist ".venv-research\Scripts\python.exe" (
    ".venv-research\Scripts\python.exe" "engine\bgm_scenario_gui.py"
) else (
    python "engine\bgm_scenario_gui.py"
)
if errorlevel 1 pause
