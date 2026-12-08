@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "RESEARCH_PY=python"
if exist ".venv-research\Scripts\python.exe" set "RESEARCH_PY=.venv-research\Scripts\python.exe"
"%RESEARCH_PY%" -c "import sys; sys.path.insert(0,'engine'); import bgm_public_cover_research as r; r.preflight()"
if errorlevel 1 (
    echo Research dependencies missing or failed self-test. Run Setup_BGM_Relation_Research.bat first.
    pause
    exit /b 1
)
"%RESEARCH_PY%" "engine\bgm_public_cover_gui.py"
if errorlevel 1 pause
