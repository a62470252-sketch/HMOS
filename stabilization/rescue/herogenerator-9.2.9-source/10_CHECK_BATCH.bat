@echo off
cd /d "%~dp0"
start "HOLSTORY Batch Preflight" "%ComSpec%" /k call "%~dp0RUN_BATCH_PREFLIGHT_INTERNAL.bat"
exit /b 0
