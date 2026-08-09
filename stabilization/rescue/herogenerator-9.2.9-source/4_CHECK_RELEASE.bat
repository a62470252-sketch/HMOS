@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title HOLSTORY HMOS Release Check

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
if not defined PY_EXE (
    echo Python was not found.
    pause
    exit /b 1
)

echo Running strict HMOS Release preflight...
echo Before continuing, inspect every scene for logos, trademarks and readable book labels.
set /p "BRAND_OK=Type YES if the manual brand check is complete: "
if /i not "%BRAND_OK%"=="YES" (
    echo RELEASE BLOCKED: manual brand verification was not confirmed.
    pause
    exit /b 1
)
"%PY_EXE%" %PY_ARGS% "%~dp0project_generator.py" --mode release --brand-verified
if errorlevel 1 (
    echo.
    echo RELEASE BLOCKED. Open RELEASE_BLOCKED.json for exact missing facts.
    pause
    exit /b 1
)
echo.
echo RELEASE PASS. Results: %~dp0project_output_release
pause
