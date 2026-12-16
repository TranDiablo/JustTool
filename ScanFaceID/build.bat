@echo off
echo Building Search IP Tool Executable...
echo.

REM Install PyInstaller if not installed
pip install pyinstaller

REM Build using spec file
pyinstaller SearchIPTool.spec

echo.
echo Build completed!
echo Executable is located in: dist\SearchIPTool.exe
echo.
pause 