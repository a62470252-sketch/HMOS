@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title HOLSTORY Project Slide Generator

set "PY_EXE="
set "PY_ARGS="

where py.exe >nul 2>nul
if not errorlevel 1 (
    py -3 -c "import cv2, numpy, PIL, openpyxl" >nul 2>nul
    if not errorlevel 1 (
        set "PY_EXE=py"
        set "PY_ARGS=-3"
    )
)

if not defined PY_EXE (
    where python.exe >nul 2>nul
    if not errorlevel 1 (
        python -c "import cv2, numpy, PIL, openpyxl" >nul 2>nul
        if not errorlevel 1 set "PY_EXE=python"
    )
)

if not defined PY_EXE (
    if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
        "%LocalAppData%\Programs\Python\Python312\python.exe" -c "import cv2, numpy, PIL, openpyxl" >nul 2>nul
        if not errorlevel 1 set "PY_EXE=%LocalAppData%\Programs\Python\Python312\python.exe"
    )
)

if not defined PY_EXE (
    if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" (
        "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -c "import cv2, numpy, PIL, openpyxl" >nul 2>nul
        if not errorlevel 1 set "PY_EXE=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
    )
)

if not defined PY_EXE (
    where py.exe >nul 2>nul
    if not errorlevel 1 (
        set "PY_EXE=py"
        set "PY_ARGS=-3"
    )
)

if not defined PY_EXE (
    where python.exe >nul 2>nul
    if not errorlevel 1 set "PY_EXE=python"
)

if not defined PY_EXE (
    echo Python was not found. Run 1_INSTALL_PYTHON.bat first.
    pause
    exit /b 1
)

echo ==========================================
echo HOLSTORY FULL QA GENERATOR v9.2 FORMAT SCENE PACKS
echo ==========================================
echo.
echo Approved layouts and verified product facts are read from HMOS_REPOSITORY.
echo Windows OCR brand checking is enabled for Preview.
echo Source files in Approved are never changed.
echo.

"%PY_EXE%" %PY_ARGS% -c "import cv2, numpy, PIL, openpyxl" >nul 2>nul
if errorlevel 1 (
    echo Installing required libraries...
    "%PY_EXE%" %PY_ARGS% -m pip install --disable-pip-version-check -r "%~dp0requirements.txt"
    if errorlevel 1 (
        echo Installation failed.
        pause
        exit /b 1
    )
)

"%PY_EXE%" %PY_ARGS% "%~dp0project_generator.py" --mode preview --ocr %*
if errorlevel 1 (
    echo.
    echo Generation failed. See the message above.
    pause
    exit /b 1
)

echo.
echo Complete. PREVIEW results: %~dp0project_output_preview
echo Preview files contain a watermark and are not for publication.
pause
