@echo off
setlocal enabledelayedexpansion

rem Disable Default App Tool v1.0.0
rem Công cụ vô hiệu hóa ứng dụng mặc định

rem --- Find ADB executable ---
set SCRIPT_DIR=%~dp0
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
    echo Press any key to exit...
    pause >nul
    exit /b
)

echo SUCCESS: Connected to %DEVICE_IP%
echo.

echo Starting disable packages...
echo -------------------------------------

REM Read packages.txt in same folder
for /f "usebackq tokens=*" %%p in ("%~dp0packages.txt") do (

    set PACKAGE_NAME=%%p

    REM Trim leading spaces
    for /f "tokens=* delims= " %%i in ("!PACKAGE_NAME!") do set PACKAGE_NAME=%%i

    REM Skip empty lines
    if "!PACKAGE_NAME!"=="" (
        REM Skip empty line - do nothing
    ) else (
        REM Skip comments starting with # // or ;
        set FIRST_CHAR=!PACKAGE_NAME:~0,1!
        set FIRST_TWO=!PACKAGE_NAME:~0,2!
        if "!FIRST_CHAR!"=="#" (
            REM skip comment line starting with #
        ) else if "!FIRST_CHAR!"==";" (
            REM skip comment line starting with ;
        ) else if "!FIRST_TWO!"=="//" (
            REM skip comment line starting with //
        ) else (
            echo Disable: !PACKAGE_NAME!
            "%ADB_PATH%" shell pm disable-user --user 0 !PACKAGE_NAME! >nul 2>&1
            echo -------------------------------------
        )
    )
)

echo Disconnecting device...
"%ADB_PATH%" disconnect

echo DONE.
pause
exit
