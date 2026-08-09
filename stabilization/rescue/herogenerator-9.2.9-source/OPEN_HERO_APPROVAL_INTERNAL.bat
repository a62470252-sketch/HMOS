@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title HOLSTORY Hero Approval Editor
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

if not defined PY_EXE if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
    set "PY_EXE=%LocalAppData%\Programs\Python\Python312\python.exe"
)

if not defined PY_EXE if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" (
    set "PY_EXE=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
)

if not defined PY_EXE (
    echo Python не найден.
    echo Запустите 1_INSTALL_PYTHON.bat, затем повторите попытку.
    echo.
    echo Это окно оставлено открытым, чтобы сообщение не исчезло.
    exit /b 1
)

echo ==========================================
echo HOLSTORY HERO APPROVAL EDITOR v8.5
echo ==========================================
echo Python: %PY_EXE% %PY_ARGS%
echo.
echo Редактор откроется в браузере автоматически.
echo Не закрывайте это окно, пока работаете с редактором.
echo Для остановки нажмите Ctrl+C или закройте окно.
echo.

"%PY_EXE%" %PY_ARGS% "%~dp0hero_approval_editor.py" %*
set "EDITOR_EXIT=%ERRORLEVEL%"

echo.
if not "%EDITOR_EXIT%"=="0" (
    echo Редактор завершился с ошибкой %EDITOR_EXIT%.
    echo Сообщение об ошибке находится выше в этом окне.
) else (
    echo Редактор остановлен.
)
echo Окно можно закрыть крестиком.
exit /b %EDITOR_EXIT%
