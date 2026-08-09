@echo off
cd /d "%~dp0"
start "HOLSTORY Fast Bulk" "%ComSpec%" /k call "%~dp0RUN_FAST_BULK_INTERNAL.bat"
exit /b 0
