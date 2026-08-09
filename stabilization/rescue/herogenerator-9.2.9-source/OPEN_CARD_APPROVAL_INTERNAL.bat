@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title HOLSTORY Card Approval Center
set "PYTHONUTF8=1"
set "PY_EXE="
set "PY_ARGS="
where py.exe >nul 2>nul
if not errorlevel 1 (
    py -3 -c "import sys" >nul 2>nul
    if not errorlevel 1 (
        set "PY_EXE=py"
        set "PY_ARGS=-3"
    )
)
if not defined PY_EXE (
    where python.exe >nul 2>nul
    if not errorlevel 1 set "PY_EXE=python"
)
if not defined PY_EXE if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set "PY_EXE=%LocalAppData%\Programs\Python\Python312\python.exe"
if not defined PY_EXE if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" set "PY_EXE=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not defined PY_EXE (
    echo Python не найден. Запустите 1_INSTALL_PYTHON.bat.
    echo Это окно оставлено открытым, чтобы сообщение не исчезло.
    exit /b 1
)
echo ==========================================
echo HOLSTORY CARD APPROVAL CENTER v8.6
echo ==========================================
echo Python: %PY_EXE% %PY_ARGS%
echo.
echo Центр откроется в браузере автоматически.
echo Не закрывайте это окно, пока работаете.
echo.
"%PY_EXE%" %PY_ARGS% "%~dp0card_approval_editor.py" %*
set "EDITOR_EXIT=%ERRORLEVEL%"
echo.
if not "%EDITOR_EXIT%"=="0" (
    echo Центр завершился с ошибкой %EDITOR_EXIT%.
    echo Сообщение об ошибке находится выше.
) else (
    echo Центр остановлен.
)
echo Окно можно закрыть крестиком.
exit /b %EDITOR_EXIT%
