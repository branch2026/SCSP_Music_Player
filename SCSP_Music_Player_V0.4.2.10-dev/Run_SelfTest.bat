@echo off
setlocal
cd /d "%~dp0"
call "%~dp0tools\PortableBuildEnv.bat"
if errorlevel 1 exit /b 1
dotnet run --project "tests\LibraryTest.csproj" -- "%~dp0tests\fixtures\Demo"
if errorlevel 1 echo Self-test failed.
pause
