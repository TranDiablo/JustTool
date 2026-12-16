import PyInstaller.__main__
import os
import sys
import io

# Đảm bảo in được tiếng Việt trên Windows console
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Thư mục hiện tại (Mini tool)
current_dir = os.path.dirname(os.path.abspath(__file__))
# Thư mục gốc dự án
project_root = os.path.dirname(current_dir)

# Các đường dẫn tài nguyên
scrcpy_dir = os.path.join(project_root, "Code", "scrcpy")
logo_path = os.path.join(project_root, "Code", "logo.png")
icon_png_path = os.path.join(current_dir, "icon.png")

if not os.path.exists(scrcpy_dir):
    print(f"Error: Không tìm thấy thư mục scrcpy tại {scrcpy_dir}")
    sys.exit(1)

build_args = [
    'mini_installer.py',
    '--onefile',
    '--noconsole',
    '--name=MiniAPKInstaller',
    f'--add-data={scrcpy_dir};scrcpy',
    '--clean'
]

# Thêm logo vào gói nếu tồn tại
if os.path.exists(logo_path):
    build_args.append(f'--add-data={logo_path};.')

# Thêm icon.png vào gói nếu tồn tại (để app dùng resource_path)
if os.path.exists(icon_png_path):
    build_args.append(f'--add-data={icon_png_path};.')
    # Dùng icon.png làm icon cho file exe (Pillow sẽ tự động convert sang ico)
    build_args.append(f'--icon={icon_png_path}')

print("Đang bắt đầu quá trình đóng gói...")
try:
    PyInstaller.__main__.run(build_args)
    print("\nBuild hoàn tất! File exe nằm trong thư mục 'dist'.")
except Exception as e:
    print(f"\nLỗi trong quá trình build: {e}")


