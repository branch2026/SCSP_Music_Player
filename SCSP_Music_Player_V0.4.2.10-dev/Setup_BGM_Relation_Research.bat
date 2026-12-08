@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PIP_CACHE_DIR=%~dp0cache\pip-research"
set "TEMP=%~dp0cache\research-temp"
set "TMP=%TEMP%"
if not exist "%TEMP%\." mkdir "%TEMP%"
if not exist ".venv-research\Scripts\python.exe" python -m venv .venv-research
if errorlevel 1 goto failed
".venv-research\Scripts\python.exe" -m pip install -r "engine\requirements-research.txt"
if errorlevel 1 goto failed
echo Research dependencies installed locally.
pause
exit /b 0
:failed
echo Research dependency setup failed.
pause
exit /b 1
