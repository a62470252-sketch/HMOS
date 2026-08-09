@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title HeroGenerator UV v1.0

set "LOG_FILE=%~dp0run_log.txt"
>"%LOG_FILE%" echo HeroGenerator UV v1.0 log
>>"%LOG_FILE%" echo Started: %date% %time%
>>"%LOG_FILE%" echo Folder: %cd%

echo ==========================================
echo HERO GENERATOR UV v1.0
echo ==========================================
echo.

set "PY_EXE="
set "PY_ARGS="

where py.exe >nul 2>nul
if not errorlevel 1 (
    py -3 -c "import sys; print(sys.executable)" >nul 2>nul
    if not errorlevel 1 (
        set "PY_EXE=py"
        set "PY_ARGS=-3"
    )
)

if not defined PY_EXE (
    where python.exe >nul 2>nul
    if not errorlevel 1 (
        python -c "import sys; print(sys.executable)" >nul 2>nul
        if not errorlevel 1 set "PY_EXE=python"
    )
)

if not defined PY_EXE (
    for /d %%D in ("%LocalAppData%\Programs\Python\Python*") do (
        if not defined PY_EXE if exist "%%~fD\python.exe" set "PY_EXE=%%~fD\python.exe"
    )
)

if not defined PY_EXE (
    for /d %%D in ("%ProgramFiles%\Python*") do (
        if not defined PY_EXE if exist "%%~fD\python.exe" set "PY_EXE=%%~fD\python.exe"
    )
)

if not defined PY_EXE goto PYTHON_NOT_FOUND

echo Python found: %PY_EXE% %PY_ARGS%
>>"%LOG_FILE%" echo Python: %PY_EXE% %PY_ARGS%
"%PY_EXE%" %PY_ARGS% -c "import sys; print(sys.version); print(sys.executable)" >>"%LOG_FILE%" 2>&1

echo.
echo [1/3] Checking required libraries...
"%PY_EXE%" %PY_ARGS% -c "import cv2, numpy, PIL" >nul 2>nul
if errorlevel 1 (
    echo Libraries are missing. Installing them now...
    >>"%LOG_FILE%" echo Installing requirements...
    "%PY_EXE%" %PY_ARGS% -m ensurepip --upgrade >>"%LOG_FILE%" 2>&1
    "%PY_EXE%" %PY_ARGS% -m pip install --disable-pip-version-check -r "%~dp0requirements.txt" >>"%LOG_FILE%" 2>&1
    if errorlevel 1 goto INSTALL_ERROR
) else (
    echo Libraries are already installed.
    >>"%LOG_FILE%" echo Requirements already installed.
)

echo.
echo [2/3] Checking the input folder...
if not exist "%~dp0input" mkdir "%~dp0input"
if not exist "%~dp0output" mkdir "%~dp0output"

set "HAS_IMAGE="
for %%F in ("%~dp0input\*.jpg" "%~dp0input\*.jpeg" "%~dp0input\*.png" "%~dp0input\*.webp") do (
    if exist "%%~fF" set "HAS_IMAGE=1"
)

if not defined HAS_IMAGE goto INPUT_EMPTY

echo Images found.
echo.
echo [3/3] Creating Hero images...
>>"%LOG_FILE%" echo Running hero.py...
"%PY_EXE%" %PY_ARGS% "%~dp0hero.py" >>"%LOG_FILE%" 2>&1
if errorlevel 1 goto PROCESSING_ERROR

echo.
echo ==========================================
echo DONE
echo Results are in the output folder.
echo ==========================================
start "" "%~dp0output"
goto END

:PYTHON_NOT_FOUND
echo.
echo ERROR: Python was not found.
echo Run 1_INSTALL_PYTHON.bat first.
>>"%LOG_FILE%" echo ERROR: Python not found.
goto END

:INPUT_EMPTY
echo.
echo ERROR: The input folder does not contain any images.
echo Put JPG, JPEG, PNG or WEBP files into:
echo %~dp0input
>>"%LOG_FILE%" echo ERROR: input folder is empty.
goto END

:INSTALL_ERROR
echo.
echo ERROR: The required libraries could not be installed.
echo Details are saved in run_log.txt.
type "%LOG_FILE%"
goto END

:PROCESSING_ERROR
echo.
echo ERROR: The images could not be processed.
echo Details are saved in run_log.txt.
type "%LOG_FILE%"

:END
echo.
echo Log file: %LOG_FILE%
echo This window will remain open. Close it with the X button.
endlocal
