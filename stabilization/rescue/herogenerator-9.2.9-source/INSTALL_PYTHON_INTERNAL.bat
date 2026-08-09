@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title Python installation for HeroGenerator

echo ==========================================
echo PYTHON INSTALLATION
echo ==========================================
echo.

where winget.exe >nul 2>nul
if errorlevel 1 goto NO_WINGET

echo Installing Python 3.12 for the current user...
winget install --exact --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto INSTALL_ERROR

echo.
echo Python installation has finished.
echo Close this window, then run 2_START_HERO.bat.
goto END

:NO_WINGET
echo Winget was not found.
echo The official Python download page will open.
start "" "https://www.python.org/downloads/windows/"
echo Install Python 3.12 and enable Add Python to PATH.
goto END

:INSTALL_ERROR
echo.
echo Python installation failed.
echo Take a screenshot of this window.

:END
echo.
echo This window will remain open. Close it with the X button.
endlocal
