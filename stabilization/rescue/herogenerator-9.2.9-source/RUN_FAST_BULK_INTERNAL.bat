@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title HOLSTORY Fast Bulk Generator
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
    echo Это окно оставлено открытым, чтобы сообщение не исчезло.
    exit /b 1
)
echo ==========================================
echo HOLSTORY FAST BULK v9.2.9 DETERMINISTIC SRGB FAST BULK
echo ==========================================
echo Неизменённые слайды будут пропущены.
echo OCR, Full QA и центры утверждения не запускаются.
echo Новые картины обрабатываются в 2 потока при достаточном объёме памяти.
echo Перед рендером автоматически проверяется вся входная партия.
echo Для каждого размера создаётся отдельный слайд 06 с полным размерным рядом.
echo.
"%PY_EXE%" %PY_ARGS% "%~dp0project_generator.py" --mode preview --fast-bulk %*
set "FAST_EXIT=%ERRORLEVEL%"
echo.
if not "%FAST_EXIT%"=="0" (
    echo FAST BULK завершился с ошибкой %FAST_EXIT%.
) else (
    echo Готово. Отчёт: %~dp0project_output_preview\FAST_BULK_REPORT.json
    echo Перед Release обязательно запустите 3_START_PROJECT_SLIDES.bat.
)
echo Окно можно закрыть крестиком.
exit /b %FAST_EXIT%
