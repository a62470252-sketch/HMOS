@echo off
cd /d "%~dp0"
start "Python installer for HeroGenerator" "%ComSpec%" /k call "%~dp0INSTALL_PYTHON_INTERNAL.bat"
exit /b 0
