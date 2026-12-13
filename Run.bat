@echo off
cd /d "%~dp0"
if not exist read.exe (
     gcc read.c -lpdh -o read.exe
     if errorlevel 1 exit /b 1
)
start "" pythonw app.py