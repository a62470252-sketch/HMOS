@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "PY_EXE="
set "PY_ARGS="

py -3 -c "import sys" >nul 2>nul
if not errorlevel 1 (
    set "PY_EXE=py"
    set "PY_ARGS=-3"
    goto PY_FOUND
)

python -c "import sys" >nul 2>nul
if not errorlevel 1 (
    set "PY_EXE=python"
    goto PY_FOUND
)

echo Python is not installed.
echo First run 1_INSTALL_PYTHON.bat
pause
exit /b 1

:PY_FOUND
"%PY_EXE%" %PY_ARGS% -m pip install --disable-pip-version-check pyinstaller
if errorlevel 1 goto ERROR
"%PY_EXE%" %PY_ARGS% -m PyInstaller --noconfirm --onefile --name HeroGenerator hero.py
if errorlevel 1 goto ERROR

echo Build complete. Open the dist folder.
start "" "%~dp0dist"
pause
exit /b 0

:ERROR
echo Build failed. Send a screenshot to the chat.
pause
exit /b 1
