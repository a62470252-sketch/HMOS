@echo off
cd /d "%~dp0"
start "HOLSTORY Hero Approval" "%ComSpec%" /k call "%~dp0OPEN_HERO_APPROVAL_INTERNAL.bat"
exit /b 0
