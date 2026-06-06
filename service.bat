@echo off
chcp 65001 > nul
title DownloadWatcher Service Manager

:: ===== Проверка прав администратора =====
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Требуются права администратора...
    powershell -Command "Start-Process '%~f0' -Verb runAs"
    exit
)
:: ========================================

set TASK_NAME=DownloadWatcher
set PROJECT_DIR=%~dp0
set PYTHONW=%PROJECT_DIR%.venv\Scripts\pythonw.exe
set SCRIPT=%PROJECT_DIR%main.py

:menu
cls
echo ==============================
echo   DownloadWatcher Manager
echo ==============================
echo.
echo 1 - Install + Start service
echo 2 - Stop + Uninstall service
echo 3 - Status
echo 4 - Exit
echo.

set /p choice=Choose option:

if "%choice%"=="1" goto install
if "%choice%"=="2" goto uninstall
if "%choice%"=="3" goto status
if "%choice%"=="4" exit

goto menu


:install
echo Installing task...

schtasks /Create /F ^
 /SC ONLOGON ^
 /RL HIGHEST ^
 /TN "%TASK_NAME%" ^
 /TR "\"%PYTHONW%\" \"%SCRIPT%\""

echo.
echo Starting task immediately...

schtasks /Run /TN "%TASK_NAME%"

echo.
echo Installed and started successfully!
pause
goto menu


:uninstall
echo Stopping task...

schtasks /End /TN "%TASK_NAME%" >nul 2>&1

echo Removing task...

schtasks /Delete /F /TN "%TASK_NAME%"

echo.
echo Stopped and removed successfully!
pause
goto menu


:status
echo.
echo ==============================
echo        TASK STATUS
echo ==============================
echo.

schtasks /Query /TN "%TASK_NAME%" /FO LIST /V >nul 2>&1

if %errorlevel% neq 0 (
    echo Status: NOT INSTALLED
    pause
    goto menu
)

for /f "tokens=2 delims=:" %%A in ('schtasks /Query /TN "%TASK_NAME%" /FO LIST ^| findstr "Status"') do (
    set STATUS=%%A
)

echo Task: %TASK_NAME%
echo Status:%STATUS%

echo.
pause
goto menu
