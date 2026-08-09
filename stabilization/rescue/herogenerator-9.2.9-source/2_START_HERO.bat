@echo off
cd /d "%~dp0"
start "HeroGenerator" "%ComSpec%" /k call "%~dp0RUN_HERO_INTERNAL.bat"
exit /b 0
