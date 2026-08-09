@echo off
setlocal
set "ROOT=%~dp0"
set "RELEASE_CENTER=%ROOT%project_output_release\CATALOG_DIVERSITY_CENTER.html"
set "PREVIEW_CENTER=%ROOT%project_output_preview\CATALOG_DIVERSITY_CENTER.html"

if exist "%RELEASE_CENTER%" (
    start "" "%RELEASE_CENTER%"
    exit /b 0
)

if exist "%PREVIEW_CENTER%" (
    start "" "%PREVIEW_CENTER%"
    exit /b 0
)

echo Центр разнообразия ещё не создан.
echo Сначала запустите генератор карточек.
pause
