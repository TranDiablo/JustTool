@echo off
setlocal enabledelayedexpansion

rem --- Find ADB executable ---
set SCRIPT_DIR=%~dp0
set ADB_PATH=

if exist "%SCRIPT_DIR%scrcpy\adb.exe" (
    set ADB_PATH=%SCRIPT_DIR%scrcpy\adb.exe
) else if exist "%SCRIPT_DIR%adb.exe" (
    set ADB_PATH=%SCRIPT_DIR%adb.exe
) else (
    where adb >nul 2>&1
    if errorlevel 1 (
        echo ERROR: ADB not found!
        echo Please ensure adb.exe exists in:
        echo   - %SCRIPT_DIR%scrcpy\adb.exe
        echo   - %SCRIPT_DIR%adb.exe
        echo   - Or adb is in system PATH
        echo.
        pause
        exit /b 1
    ) else (
        set ADB_PATH=adb
    )
)

echo -------------------------------------
set /p DEVICE_IP=Enter device IP:
echo Trying to connect to %DEVICE_IP%...
echo -------------------------------------

for /f "tokens=1,*" %%a in ('"%ADB_PATH%" connect %DEVICE_IP% 2^>^&1') do (
    set CONNECT_MSG=%%a %%b
    echo Response: %%a %%b
)

echo %CONNECT_MSG% | findstr /i "connected" >nul
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Could not connect to %DEVICE_IP%
    pause
    exit /b
)

echo SUCCESS: Connected to %DEVICE_IP%
echo.

echo Cleaning folder: /sdcard/Download
echo -------------------------------------

"%ADB_PATH%" shell "if [ -d /sdcard/Download ]; then find /sdcard/Download -mindepth 1 -delete; fi" >nul 2>&1

if %errorlevel% neq 0 (
    echo ERROR: Failed to clean folder
) else (
    echo SUCCESS: Folder cleaned
)

echo.
echo Disconnecting device...
"%ADB_PATH%" disconnect >nul 2>&1

echo DONE.
pause
exit
