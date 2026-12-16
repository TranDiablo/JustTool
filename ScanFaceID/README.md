# Search IP Tool

Tool tìm kiếm IP với giao diện dark mode, hỗ trợ ping và kết nối ADB.

## Tính năng

- Giao diện dark mode hiện đại
- Quét dải IP tự động (từ .2 đến .255)
- Ping mỗi IP 2 lần
- Kết nối ADB với timeout 2 giây
- Dừng tự động khi tìm thấy IP có thể kết nối
- Log real-time với màu sắc phân biệt
- Nút "Tiếp tục" khi đã kết nối thành công
- Tự động disconnect tất cả ADB khi dừng quét hoặc thoát app
- Nút "Xem màn hình" để mở scrcpy khi đã kết nối ADB thành công

## Yêu cầu hệ thống

- Python 3.6 trở lên
- ADB (Android Debug Bridge) đã cài đặt và có trong PATH
- Thư mục scrcpy chứa scrcpy.exe trong cùng thư mục với tool (để xem màn hình)
- Windows (đã test trên Windows 10)

## Cách sử dụng

### Cách 1: Sử dụng file batch

1. Double-click file `run_tool.bat` hoặc `run_here.bat`
2. Hoặc mở Command Prompt trong thư mục chứa tool và chạy:
   ```bash
   run_tool.bat
   ```

### Cách 2: Chạy trực tiếp Python

1. Mở Command Prompt trong thư mục chứa tool
2. Chạy lệnh:
   ```bash
   python search_ip_tool.py
   ```

### Sử dụng tool:

1. Nhập dải IP cần quét (ví dụ: `10.128.85`)
2. Nhấn nút "QUÉT" để bắt đầu
3. Tool sẽ tự động:
   - Ping từng IP trong dải từ .2 đến .255
   - Thử kết nối ADB nếu ping thành công
   - Dừng khi tìm thấy IP có thể kết nối

## Giao diện

- **Dark mode**: Giao diện tối với text màu trắng
- **Bold text**: Tất cả text đều sử dụng font bold
- **Log màu sắc**:
  - Trắng: Thông tin thường
  - Xanh lá: Thành công
  - Đỏ: Lỗi
  - Vàng: Cảnh báo

## Nút điều khiển

- **QUÉT**: Bắt đầu quét mới
- **TIẾP TỤC**: Tiếp tục quét sau khi đã kết nối thành công
- **DỪNG**: Dừng quét hiện tại
- **XEM MÀN HÌNH**: Mở scrcpy để xem màn hình thiết bị (chỉ khả dụng khi đã kết nối ADB)

## Đóng gói thành file EXE

Để tạo file exe có thể chạy trên máy khác mà không cần Python:

### Cách 1: Sử dụng build.bat (Đơn giản)

```bash
build.bat
```

### Cách 2: Sử dụng Python script

```bash
python build_exe.py
```

### Cách 3: Sử dụng PyInstaller trực tiếp

```bash
pip install pyinstaller
pyinstaller SearchIPTool.spec
```

File exe sẽ được tạo tại `dist/SearchIPTool.exe`

## Lưu ý

- Đảm bảo ADB đã được cài đặt và có thể chạy từ command line
- Tool sẽ tự động dừng khi tìm thấy IP đầu tiên có thể kết nối ADB
- Có thể tiếp tục quét từ IP tiếp theo sau khi đã kết nối thành công
- File exe đã bao gồm tất cả dependencies và scrcpy, chỉ cần ADB trên máy đích
