@echo off
cd /d "%~dp0"
dotnet run --project "tests\LibraryTest.csproj" -- "%~dp0Demo"
if errorlevel 1 echo Self-test failed.
pause
