@echo off
cd /d "%~dp0"
start "HOLSTORY Project Slides" "%ComSpec%" /k call "%~dp0RUN_PROJECT_INTERNAL.bat"
exit /b 0
