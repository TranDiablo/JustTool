# ATIN FaceID Tool v1.0.0 - Công cụ quản lý chuyên nghiệp

Công cụ quản lý và cài đặt ứng dụng cho thiết bị FaceID/máy chấm công với giao diện chuyên nghiệp.

## Tính năng

### Quản lý thiết bị
- Thêm/xóa địa chỉ IP thiết bị
- Import danh sách IP từ file txt
- Quét và kết nối tự động với thiết bị
- Ping kiểm tra trạng thái thiết bị
- Hỗ trợ nhiều thiết bị cùng lúc

### Cài đặt APK
- Cài đặt file APK lên thiết bị
- Cài đặt hàng loạt trên nhiều thiết bị
- Chọn file APK dễ dàng
- Hiển thị tiến trình cài đặt

### Điều khiển thiết bị
- Mở ứng dụng trên thiết bị
- Khởi động lại thiết bị (reboot)
- Xem màn hình thiết bị bằng scrcpy
- Ghi chú mở rộng để lưu thông tin khi làm việc

### Giao diện
- Dark mode chuyên nghiệp
- 3 panel với chức năng phân tách:
  - **Panel trái**: Quản lý IP và APK
  - **Panel giữa**: Điều khiển thiết bị
  - **Panel phải**: Ghi chú mở rộng
- Hiển thị log real-time
- Ghi chú chiếm hết layout panel phải

## Cấu trúc thư mục

```
ATINFaceIDTool/
├── main.py                      # Entry point
├── config.py                    # Cấu hình màu sắc, đường dẫn
├── requirements.txt             # Dependencies
├── build_exe.py                 # Script build exe
├── core/                        # Logic xử lý
│   ├── adb_manager.py          # Quản lý kết nối ADB
│   ├── apk_handler.py          # Xử lý cài đặt APK
│   ├── device_manager.py       # Quản lý danh sách thiết bị
│   └── ui_state_manager.py     # Quản lý trạng thái UI
├── ui/                          # Giao diện
│   ├── main_window.py          # Cửa sổ chính
│   ├── left_panel.py           # Panel trái (IP, APK)
│   ├── middle_panel.py         # Panel giữa (Điều khiển)
│   ├── right_panel.py          # Panel phải (Ghi chú)
│   ├── dialogs.py              # Hộp thoại
│   └── styles.py               # Style UI
├── utils/                       # Tiện ích
├── scrcpy/                      # Công cụ scrcpy
├── threads/                     # Xử lý đa luồng
│   ├── connection_thread.py    # Thread kết nối
│   ├── ping_thread.py          # Thread ping
│   └── batch_operations.py     # Thread thao tác hàng loạt
├── build/                       # Thư mục build
├── dist/                        # Thư mục exe
├── icon.ico                     # Icon ứng dụng
└── logo.png                     # Logo
```

## Yêu cầu hệ thống

- Python 3.7 trở lên
- Windows 10 trở lên
- ADB (Android Debug Bridge) được cài đặt
- Thiết bị Android đã bật USB Debugging

## Cài đặt

```bash
pip install -r requirements.txt
```

## Cách sử dụng

### Chạy ứng dụng

```bash
python main.py
```

### Chạy file exe (đã build)

Nếu đã build thành exe, chạy file trong thư mục `dist/`

### Sử dụng giao diện

#### Panel trái - Quản lý IP và APK

1. **Thêm IP**:
   - Nhập địa chỉ IP vào ô input
   - Nhấn nút "Thêm IP"

2. **Import IP từ file**:
   - Nhấn nút "Import IP"
   - Chọn file txt chứa danh sách IP (mỗi dòng một IP)

3. **Xóa IP**:
   - Chọn IP trong danh sách
   - Nhấn nút "Xóa IP"
   - Hoặc chọn "Xóa tất cả" để xóa toàn bộ

4. **Chọn APK**:
   - Nhấn nút "Chọn APK"
   - Chọn file .apk cần cài đặt

5. **Thao tác hàng loạt**:
   - Ping tất cả: Kiểm tra trạng thái tất cả thiết bị
   - Cài đặt tất cả: Cài đặt APK lên tất cả thiết bị
   - Mở app tất cả: Mở ứng dụng trên tất cả thiết bị
   - Reboot tất cả: Khởi động lại tất cả thiết bị

#### Panel giữa - Điều khiển thiết bị

1. **Kết nối thiết bị**:
   - Chọn IP trong danh sách
   - Nhấn nút "Kết nối"
   - Nút sẽ đổi thành "Ngắt kết nối" khi đã kết nối

2. **Cài đặt APK**:
   - Chọn file APK trước
   - Chọn IP thiết bị
   - Nhấn nút "Cài đặt"

3. **Mở ứng dụng**:
   - Nhập package name của ứng dụng
   - Chọn IP thiết bị
   - Nhấn nút "Mở App"

4. **Xem màn hình**:
   - Kết nối với thiết bị trước
   - Nhấn nút "Xem màn hình"
   - Scrcpy sẽ mở để hiển thị màn hình

5. **Reboot thiết bị**:
   - Chọn IP thiết bị
   - Nhấn nút "Reboot"

#### Panel giữa - Log

- Hiển thị log real-time của các thao tác
- Nhấn nút "Xóa Log" để làm sạch

#### Panel phải - Ghi chú

- Khu vực ghi chú mở rộng để chiếm hết layout
- Được sử dụng để lưu trữ thông tin khi làm việc
- Nhấn nút "Xóa ghi chú" để làm sạch

## Build thành exe

```bash
python build_exe.py
```

File exe sẽ được tạo trong thư mục `dist/`

## Định dạng file import IP

File txt với mỗi dòng một địa chỉ IP:

```
192.168.1.100
192.168.1.101
192.168.1.102
```

## Lệnh ADB sử dụng

- Kết nối: `adb connect <IP>`
- Ngắt kết nối: `adb disconnect <IP>`
- Cài đặt APK: `adb -s <IP> install -r <path_to_apk>`
- Mở app: `adb -s <IP> shell monkey -p <package> -c android.intent.category.LAUNCHER 1`
- Reboot: `adb -s <IP> reboot`
- Xem màn hình: `scrcpy -s <IP>`

## Xử lý lỗi

- **Không kết nối được**: Kiểm tra IP, đảm bảo thiết bị và máy tính cùng mạng
- **ADB không tìm thấy**: Cài đặt ADB và thêm vào PATH, hoặc đặt adb.exe vào thư mục scrcpy/
- **Scrcpy không chạy**: Kiểm tra file scrcpy.exe trong thư mục scrcpy/
- **Cài đặt APK thất bại**: Kiểm tra quyền truy cập và dung lượng thiết bị

## Lưu ý

- Thiết bị và máy tính phải cùng mạng nội bộ
- Thư mục scrcpy phải đi kèm với exe để sử dụng tính năng xem màn hình
- Các thao tác hàng loạt sẽ xử lý từng thiết bị một cách tuần tự
- Log được hiển thị real-time để theo dõi tiến trình
