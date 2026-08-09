@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title HOLSTORY Batch Preflight
set "PYTHONUTF8=1"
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
    echo Python не найден. Запустите 1_INSTALL_PYTHON.bat.
    exit /b 1
)
echo ==========================================
echo HOLSTORY BATCH PREFLIGHT v9.2 FORMAT SCENE PACKS
echo ==========================================
echo Проверяю картины, дубликаты, разрешение, цвет и свободное место.
echo Слайды создаваться не будут.
echo.
"%PY_EXE%" %PY_ARGS% "%~dp0project_generator.py" --mode preview --preflight-only %*
set "CHECK_EXIT=%ERRORLEVEL%"
echo.
if exist "%~dp0project_output_preview\BATCH_PREFLIGHT_REPORT.html" (
    echo Отчёт: %~dp0project_output_preview\BATCH_PREFLIGHT_REPORT.html
    if not defined HOLSTORY_NO_OPEN start "" "%~dp0project_output_preview\BATCH_PREFLIGHT_REPORT.html"
)
if "%CHECK_EXIT%"=="0" (
    echo Проверка завершена. Готовые файлы можно запускать через 9_START_FAST_BULK.bat.
) else (
    echo Партия заблокирована. Откройте отчёт и исправьте отмеченные файлы.
)
echo Окно можно закрыть крестиком.
exit /b %CHECK_EXIT%
