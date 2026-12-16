@echo off
setlocal enabledelayedexpansion

rem Disable Default App Tool v1.0.0
rem Công cụ vô hiệu hóa ứng dụng mặc định trên nhiều thiết bị

set SCRIPT_DIR=%~dp0
set DEVICES_FILE=%SCRIPT_DIR%devices.txt
set PACKAGES_FILE=%SCRIPT_DIR%packages.txt
set CONNECT_FAIL_LOG=%SCRIPT_DIR%connect_fail.log

rem --- Find ADB executable ---
set ADB_PATH=
rem Check for adb.exe in scrcpy folder
if exist "%SCRIPT_DIR%scrcpy\adb.exe" (
    set ADB_PATH=%SCRIPT_DIR%scrcpy\adb.exe
) else if exist "%SCRIPT_DIR%adb.exe" (
    set ADB_PATH=%SCRIPT_DIR%adb.exe
    ) else (
        rem Check if adb is in PATH
        where adb >nul 2>&1
        if errorlevel 1 (
            rem ADB not in PATH, show error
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
echo   MULTI DEVICE PACKAGE DISABLER
echo =====================================
echo.

if not exist "%DEVICES_FILE%" (
    echo Missing devices file: %DEVICES_FILE%
    pause
    exit /b 1
)

if not exist "%PACKAGES_FILE%" (
    echo Missing packages file: %PACKAGES_FILE%
    pause
    exit /b 1
)

rem --- Read devices.txt ---
for /f "usebackq tokens=*" %%d in ("%DEVICES_FILE%") do (

    set DEVICE_IP=%%d

    rem Trim leading spaces
    for /f "tokens=* delims= " %%i in ("!DEVICE_IP!") do set DEVICE_IP=%%i

    if "!DEVICE_IP!"=="" (
        rem Skip empty lines - do nothing, continue to next iteration
    ) else (
        rem Count devices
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
            echo Working on !DEVICE_IP!
            echo -------------------------------------

            rem --- Read packages list ---
            for /f "usebackq tokens=*" %%p in ("%PACKAGES_FILE%") do (

                set PACKAGE_NAME=%%p

                rem Trim leading spaces
                for /f "tokens=* delims= " %%i in ("!PACKAGE_NAME!") do set PACKAGE_NAME=%%i

                rem Skip empty lines
                if "!PACKAGE_NAME!"=="" (
                    rem Skip empty line - do nothing
                ) else (
                    rem Skip comments starting with # // or ;
                    set FIRST_CHAR=!PACKAGE_NAME:~0,1!
                    set FIRST_TWO=!PACKAGE_NAME:~0,2!
                    if "!FIRST_CHAR!"=="#" (
                        rem skip comment line starting with #
                    ) else if "!FIRST_CHAR!"==";" (
                        rem skip comment line starting with ;
                    ) else if "!FIRST_TWO!"=="//" (
                        rem skip comment line starting with //
                    ) else (
                        echo Disable: !PACKAGE_NAME!
                        "%ADB_PATH%" -s !DEVICE_IP!:5555 shell pm disable-user --user 0 !PACKAGE_NAME! >nul 2>&1
                    )
                )
            )

            echo Disconnecting device !DEVICE_IP!
            "%ADB_PATH%" disconnect !DEVICE_IP!:5555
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
