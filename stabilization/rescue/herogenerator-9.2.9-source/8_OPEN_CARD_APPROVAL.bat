@echo off
cd /d "%~dp0"
start "HOLSTORY Card Approval" "%ComSpec%" /k call "%~dp0OPEN_CARD_APPROVAL_INTERNAL.bat"
exit /b 0
