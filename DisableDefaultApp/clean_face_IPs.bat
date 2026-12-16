@echo off
setlocal enabledelayedexpansion

set SCRIPT_DIR=%~dp0
set DEVICES_FILE=%SCRIPT_DIR%devices.txt
set CONNECT_FAIL_LOG=%SCRIPT_DIR%connect_fail.log

rem ===== TARGET FOLDER =====
set TARGET_PATH=/sdcard/Download

rem --- Find ADB executable ---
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

del "%CONNECT_FAIL_LOG%" >nul 2>&1

set VALID_COUNT=0
set FAILED_CONNECT_COUNT=0

echo =====================================
echo     MULTI DEVICE FOLDER CLEANER
echo =====================================
echo Target path: %TARGET_PATH%
echo.

if not exist "%DEVICES_FILE%" (
    echo Missing devices file: %DEVICES_FILE%
    pause
    exit /b 1
)

rem --- Read devices.txt ---
for /f "usebackq tokens=*" %%d in ("%DEVICES_FILE%") do (

    set DEVICE_IP=%%d

    rem Trim leading spaces
    for /f "tokens=* delims= " %%i in ("!DEVICE_IP!") do set DEVICE_IP=%%i

    rem Skip empty lines
    if "!DEVICE_IP!"=="" (
        rem do nothing
    ) else (
        set /a VALID_COUNT+=1

        echo Connecting to device: !DEVICE_IP!
        "%ADB_PATH%" connect !DEVICE_IP! | findstr /i "connected" >nul

        if !errorlevel! neq 0 (
            echo FAILED to connect: !DEVICE_IP!
            echo !DEVICE_IP! >> "%CONNECT_FAIL_LOG%"
            echo -------------------------------------
            set /a FAILED_CONNECT_COUNT+=1
        ) else (
            echo SUCCESS: Connected to !DEVICE_IP!
            echo Cleaning folder on !DEVICE_IP!
            echo -------------------------------------

            "%ADB_PATH%" -s !DEVICE_IP!:5555 shell "if [ -d %TARGET_PATH% ]; then find %TARGET_PATH% -mindepth 1 -delete; fi" >nul 2>&1

            if !errorlevel! neq 0 (
                echo ERROR: Failed to clean %TARGET_PATH%
            ) else (
                echo SUCCESS: Folder cleaned
            )

            echo Disconnecting device !DEVICE_IP!
            "%ADB_PATH%" disconnect !DEVICE_IP!:5555 >nul 2>&1
            echo -------------------------------------
        )
    )
)

echo.
echo =====================================
echo              SUMMARY
echo =====================================
echo Total devices processed: %VALID_COUNT%
echo Total devices failed to connect: %FAILED_CONNECT_COUNT%
echo.

if exist "%CONNECT_FAIL_LOG%" (
    echo IPs failed to connect:
    type "%CONNECT_FAIL_LOG%"
    echo.
)

echo Done.
pause
exit
