@echo off
echo Building APK Extractor...

REM Cài đặt các dependencies
pip install --user -r requirements.txt
pip install --user pyinstaller

REM Xóa thư mục build và dist nếu tồn tại
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Build ứng dụng
pyinstaller --clean apk_extractor.spec

echo Build complete!
echo Executable is in the dist folder
pause 