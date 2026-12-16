import os
import subprocess
import sys

def install_pyinstaller():
    """Install PyInstaller if not already installed"""
    try:
        import PyInstaller
        print("PyInstaller đã được cài đặt")
    except ImportError:
        print("Đang cài đặt PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("PyInstaller đã được cài đặt thành công")

def build_exe():
    """Build the executable"""
    print("Bắt đầu đóng gói thành file exe...")
    
    # PyInstaller command with all necessary options
    cmd = [
        "pyinstaller",
        "--onefile",                    # Tạo 1 file exe duy nhất
        "--windowed",                   # Không hiển thị console window
        "--name=SearchIPTool",          # Tên file exe
        "--icon=icon.ico",              # Icon (nếu có)
        "--add-data=scrcpy;scrcpy",     # Include scrcpy folder nếu có
        "--hidden-import=tkinter",      # Đảm bảo tkinter được include
        "--hidden-import=subprocess",   # Đảm bảo subprocess được include
        "--hidden-import=threading",    # Đảm bảo threading được include
        "--hidden-import=ipaddress",    # Đảm bảo ipaddress được include
        "--hidden-import=datetime",     # Đảm bảo datetime được include
        "--hidden-import=time",         # Đảm bảo time được include
        "--clean",                      # Xóa cache trước khi build
        "--noconfirm",                  # Không hỏi xác nhận khi ghi đè
        "search_ip_tool.py"
    ]
    
    # Remove icon option if icon file doesn't exist
    if not os.path.exists("icon.ico"):
        cmd.remove("--icon=icon.ico")
    
    # Remove scrcpy option if scrcpy folder doesn't exist
    if not os.path.exists("scrcpy"):
        cmd.remove("--add-data=scrcpy;scrcpy")
    
    try:
        subprocess.run(cmd, check=True)
        print("Đóng gói thành công!")
        print("File exe được tạo tại: dist/SearchIPTool.exe")
        
        # Create a simple batch file to run the exe
        with open("run_SearchIPTool.bat", "w") as f:
            f.write("@echo off\n")
            f.write("echo Starting Search IP Tool...\n")
            f.write("SearchIPTool.exe\n")
            f.write("pause\n")
        
        print("File run_SearchIPTool.bat đã được tạo")
        
    except subprocess.CalledProcessError as e:
        print(f"Lỗi khi đóng gói: {e}")
        return False
    
    return True

def main():
    print("=== TOOL ĐÓNG GÓI SEARCH IP TOOL ===\n")
    
    # Check if main script exists
    if not os.path.exists("search_ip_tool.py"):
        print("Lỗi: Không tìm thấy file search_ip_tool.py")
        return
    
    # Install PyInstaller
    install_pyinstaller()
    
    # Build executable
    if build_exe():
        print("\n=== HOÀN THÀNH ===")
        print("File exe đã được tạo thành công!")
        print("Bạn có thể copy file dist/SearchIPTool.exe sang máy khác để chạy.")
        print("Lưu ý: Đảm bảo máy đích có ADB và scrcpy.exe (nếu cần).")
    else:
        print("\n=== LỖI ===")
        print("Đóng gói thất bại. Vui lòng kiểm tra lỗi ở trên.")

if __name__ == "__main__":
    main() 