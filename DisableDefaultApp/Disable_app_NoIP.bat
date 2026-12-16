@echo off
setlocal enabledelayedexpansion

rem Disable Default App Tool v1.0.0
rem Công cụ vô hiệu hóa ứng dụng (không cần IP)

title AUTO DISABLE PACKAGES FOR CONNECTED DEVICES

echo =====================================
echo   AUTO DISABLE PACKAGES (ADB DEVICES)
echo =====================================
echo.

REM Check packages file
if not exist packages.txt (
    echo ERROR: packages.txt not found!
    pause
    exit /b
)

REM Create temp device list
adb devices > device_list_raw.txt

echo Connected devices:
echo -------------------------------------
set DEVICE_COUNT=0
> devices_clean.txt echo.

for /f "tokens=1,2" %%A in (device_list_raw.txt) do (
    if NOT "%%A"=="List" (
        if "%%B"=="device" (
            echo Found device: %%A
            echo %%A>>devices_clean.txt
            set /a DEVICE_COUNT+=1
        )
    )
)

if %DEVICE_COUNT%==0 (
    echo.
    echo No active ADB devices found!
    pause
    exit /b
)

echo -------------------------------------
echo Total devices detected: %DEVICE_COUNT%
echo.

REM Disable packages on each device
set FAILED=0

for /f %%D in (devices_clean.txt) do (
    echo Processing device: %%D
    echo -------------------------------------

    for /f "usebackq tokens=* delims=" %%P in ("packages.txt") do (
        set LINE=%%P

        REM skip empty lines
        if "!LINE!"=="" (
            continue
        )

        REM skip commented lines starting with #
        echo !LINE! | findstr /b "#">nul
        if !errorlevel! == 0 (
            echo Skipped comment: !LINE!
            continue
        )

        echo Disable: !LINE! on %%D
        adb -s %%D shell pm disable-user --user 0 !LINE!
    )
    
    echo Disconnecting %%D
    echo.
)

echo =====================================
echo               SUMMARY
echo =====================================
echo Devices processed: %DEVICE_COUNT%
echo Done disabling all packages.
echo =====================================

pause
exit /b
