import PyInstaller.__main__
import os

# Đường dẫn tới file main.py
script_path = "main.py"

options = [
    script_path,
    '--onefile',
    '--windowed',
    '--clean',
    '--name=ATINFaceIDTool',
    '--icon=icon.ico',
    # Bundling icons and logos so resource_path works
    '--add-data=icon.ico;.',
    '--add-data=logo.png;.',
    '--add-data=scrcpy;scrcpy',
    # Đảm bảo các thư mục module được bao gồm
    '--add-data=ui;ui',
    '--add-data=core;core',
    '--add-data=utils;utils',
    '--add-data=threads;threads',
    '--hidden-import=PIL',
    '--hidden-import=PIL.Image',
    '--hidden-import=PIL.ImageTk',
    '--collect-all=tkinter',
    '--collect-all=openpyxl',
    '--collect-all=PIL',
]

try:
    print(f"Bắt đầu đóng gói ứng dụng từ {script_path}...")
    PyInstaller.__main__.run(options)
    print("\nĐóng gói thành công! Kiểm tra thư mục 'dist' để lấy file .exe")
except Exception as e:
    print(f"\nLỗi khi đóng gói: {e}")
